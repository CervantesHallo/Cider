#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0600
#include <windows.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

enum { ROUNDS = 16, LIMIT = 4000 };

static volatile LONG stop, counter;
static char nonce[17];

static void require(int ok, const char *name)
{
    if (ok) return;
    fprintf(stderr, "thread context failure %s %lu\n", name, GetLastError());
    ExitProcess(3);
}

static LONG value(void)
{
    return InterlockedCompareExchange(&counter, 0, 0);
}

static DWORD WINAPI run(void *unused)
{
    (void)unused;
    while (!InterlockedCompareExchange(&stop, 0, 0)) InterlockedIncrement(&counter);
    return 71;
}

static void progress(LONG old)
{
    ULONGLONG begin = GetTickCount64();
    while (value() == old) {
        require(GetTickCount64() - begin < LIMIT, "no progress");
        Sleep(1);
    }
}

static void snapshot(HANDLE thread, CONTEXT *state)
{
    memset(state, 0, sizeof(*state));
    state->ContextFlags = CONTEXT_CONTROL | CONTEXT_INTEGER;
    require(GetThreadContext(thread, state), "get");
    require((state->ContextFlags & (CONTEXT_CONTROL | CONTEXT_INTEGER)) == (CONTEXT_CONTROL | CONTEXT_INTEGER), "flags");
}

static int equal(const CONTEXT *a, const CONTEXT *b)
{
#ifdef _WIN64
    return a->Rip && a->Rsp && a->Rip == b->Rip && a->Rsp == b->Rsp &&
           a->Rbp == b->Rbp && a->Rbx == b->Rbx && a->Rsi == b->Rsi && a->Rdi == b->Rdi &&
           a->Rax == b->Rax && a->Rcx == b->Rcx && a->Rdx == b->Rdx &&
           a->R8 == b->R8 && a->R9 == b->R9 && a->R10 == b->R10 && a->R11 == b->R11 &&
           a->R12 == b->R12 && a->R13 == b->R13 && a->R14 == b->R14 && a->R15 == b->R15;
#else
    return a->Eip && a->Esp && a->Eip == b->Eip && a->Esp == b->Esp &&
           a->Ebp == b->Ebp && a->Ebx == b->Ebx && a->Esi == b->Esi && a->Edi == b->Edi &&
           a->Eax == b->Eax && a->Ecx == b->Ecx && a->Edx == b->Edx;
#endif
}

static void exercise(unsigned terminate)
{
    DWORD tid, code;
    InterlockedExchange(&stop, 0);
    InterlockedExchange(&counter, 0);
    HANDLE thread = CreateThread(NULL, 0, run, NULL, CREATE_SUSPENDED, &tid);
    require(thread && tid && !value(), "create suspended");
    require(ResumeThread(thread) == 1, "initial resume");
    progress(0);
    for (unsigned i = 0; i < ROUNDS; ++i) {
        CONTEXT a, b;
        require(SuspendThread(thread) == 0, "suspend");
        snapshot(thread, &a);
        LONG fixed = value();
        require(SuspendThread(thread) == 1, "nested suspend");
        a.ContextFlags = CONTEXT_CONTROL | CONTEXT_INTEGER;
        require(SetThreadContext(thread, &a), "write back");
        snapshot(thread, &b);
        require(equal(&a, &b), "round trip");
        require(ResumeThread(thread) == 2, "nested resume");
        require(WaitForSingleObject(thread, 1) == WAIT_TIMEOUT && value() == fixed, "premature resume");
        if (terminate && i == ROUNDS - 1) {
            require(TerminateThread(thread, 83), "terminate suspended");
        } else {
            require(ResumeThread(thread) == 1, "resume");
            progress(fixed);
        }
        require(printf("{\"step\":%u,\"index\":%u,\"tid\":%lu,\"fixed\":%ld}\n", terminate, i, tid, fixed) > 0, "step");
    }
    if (!terminate) InterlockedExchange(&stop, 1);
    require(WaitForSingleObject(thread, LIMIT) == WAIT_OBJECT_0, "join");
    require(GetExitCodeThread(thread, &code) && code == (terminate ? 83u : 71u), "exit status");
    require(WaitForSingleObject(thread, 0) == WAIT_OBJECT_0 && CloseHandle(thread), "retire");
    require(printf("{\"closed\":%u,\"tid\":%lu,\"exit\":%lu}\n", terminate, tid, code) > 0, "report exit");
}

int main(int argc, char **argv)
{
    if (argc != 2 || strcmp(argv[1], "--exercise")) return 2;
    require(GetEnvironmentVariableA("WAITALL_RUN_ID", nonce, sizeof(nonce)) == 16 &&
            strspn(nonce, "0123456789abcdef") == 16, "nonce");
    require(printf("{\"nonce\":\"%s\",\"bits\":%u,\"rounds\":%d}\n", nonce, (unsigned)(8 * sizeof(void *)), ROUNDS) > 0, "start");
    exercise(0);
    exercise(1);
    require(printf("{\"complete\":true,\"nonce\":\"%s\"}\n", nonce) > 0 && !fflush(stdout) && !ferror(stdout), "finish");
    return 0;
}
