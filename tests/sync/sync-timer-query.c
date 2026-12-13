#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0600
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

enum { ROUNDS = 64, LIMIT = 4000 };

struct timer_info {
    LARGE_INTEGER remaining;
    BOOLEAN state;
};

struct worker {
    HANDLE start, done, timer;
    DWORD tid;
    unsigned consumed;
};

static LONG (WINAPI *query)(HANDLE, ULONG, void *, ULONG, ULONG *);

static void check(int ok, const char *step)
{
    if (ok) return;
    fprintf(stderr, "timer query failure %s %lu\n", step, GetLastError());
    ExitProcess(3);
}

static unsigned read_state(HANDLE timer)
{
    struct timer_info info = {0};
    ULONG length = 0;
    check(query(timer, 0, &info, sizeof(info), &length) == 0 && length == sizeof(info) &&
          info.state <= 1, "read state");
    return info.state;
}

static void arm(HANDLE timer, int64_t delay)
{
    LARGE_INTEGER due;
    due.QuadPart = -delay;
    check(SetWaitableTimer(timer, &due, 0, NULL, NULL, FALSE), "arm");
}

static DWORD WINAPI consume(void *arg)
{
    struct worker *w = arg;
    w->tid = GetCurrentThreadId();
    for (unsigned i = 0; i < ROUNDS; ++i) {
        check(WaitForSingleObject(w->start, LIMIT) == WAIT_OBJECT_0, "handoff");
        check(WaitForSingleObject(w->timer, LIMIT) == WAIT_OBJECT_0, "consumer");
        ++w->consumed;
        check(SetEvent(w->done), "ack");
    }
    return 0;
}

static HANDLE restrict_handle(HANDLE object, DWORD access)
{
    HANDLE result = NULL, process = GetCurrentProcess();
    check(DuplicateHandle(process, object, process, &result, access, FALSE, 0) && result, "duplicate");
    return result;
}

static void exercise(unsigned manual)
{
    struct worker w = {0};
    HANDLE timer = CreateWaitableTimerW(NULL, manual, NULL);
    check(timer != NULL, "timer");
    HANDLE reader = restrict_handle(timer, TIMER_QUERY_STATE);
    w.timer = restrict_handle(timer, SYNCHRONIZE);
    struct timer_info info = {0};
    ULONG length = 0;
    LONG status = query(w.timer, 0, &info, sizeof(info), &length);
    check((DWORD)status == 0xc0000022u, "query access");
    check(!read_state(reader), "initial");
    w.start = CreateEventW(NULL, FALSE, FALSE, NULL);
    w.done = CreateEventW(NULL, FALSE, FALSE, NULL);
    check(w.start && w.done, "gates");
    HANDLE waiter = CreateThread(NULL, 0, consume, &w, 0, NULL);
    check(waiter != NULL, "start");
    for (unsigned i = 0; i < ROUNDS; ++i) {
        ULONGLONG now = GetTickCount64();
        arm(timer, 10000);
        while (!read_state(reader)) {
            check(GetTickCount64() - now < LIMIT, "timer never observed");
            Sleep(1);
        }
        for (unsigned j = 0; j < 4; ++j) check(read_state(reader), "consumed by query");
        check(SetEvent(w.start), "go");
        unsigned racing = read_state(reader);
        check(WaitForSingleObject(w.done, LIMIT) == WAIT_OBJECT_0, "completion");
        unsigned after = read_state(reader);
        for (unsigned j = 0; j < 4; ++j) check(read_state(reader) == after, "unstable after");
        DWORD poll = WaitForSingleObject(w.timer, 0);
        check(poll == (manual ? WAIT_OBJECT_0 : WAIT_TIMEOUT), "consumption count");
        check(CancelWaitableTimer(timer), "cancel");
        unsigned canceled = read_state(reader);
        check(WaitForSingleObject(w.timer, 0) == poll, "cancel changed state");
        ULONGLONG before = GetTickCount64();
        arm(timer, 600000000);
        check(!read_state(reader) && WaitForSingleObject(w.timer, 0) == WAIT_TIMEOUT, "old signal");
        check(CancelWaitableTimer(timer) && !read_state(reader) && GetTickCount64() - before < 10000,
              "pre-expiry cancel");
        check(printf("{\"manual\":%u,\"round\":%u,\"racing\":%u,\"after\":%u,\"poll\":%lu,\"cancel\":%u}\n",
                     manual, i, racing, after, poll, canceled) > 0, "write");
    }
    DWORD exit_code;
    check(WaitForSingleObject(waiter, LIMIT) == WAIT_OBJECT_0 && GetExitCodeThread(waiter, &exit_code) &&
          exit_code == 0 && w.consumed == ROUNDS && w.tid, "join");
    check(CloseHandle(waiter) && CloseHandle(w.start) && CloseHandle(w.done) && CloseHandle(w.timer) &&
          CloseHandle(reader) && CloseHandle(timer), "close");
    check(printf("{\"manual\":%u,\"joined\":%u,\"tid\":%lu,\"denied\":%lu}\n",
                 manual, w.consumed, w.tid, (DWORD)status) > 0, "finished");
}

int main(int argc, char **argv)
{
    char nonce[17];
    if (argc != 2 || strcmp(argv[1], "--query")) return 2;
    check(GetEnvironmentVariableA("WAITALL_RUN_ID", nonce, sizeof(nonce)) == 16 &&
          strspn(nonce, "0123456789abcdef") == 16, "session");
    FARPROC entry = GetProcAddress(GetModuleHandleW(L"ntdll.dll"), "NtQueryTimer");
    check(entry && sizeof(entry) == sizeof(query), "query API");
    memcpy(&query, &entry, sizeof(entry));
    check(printf("{\"nonce\":\"%s\",\"bits\":%u,\"rounds\":%u}\n", nonce, (unsigned)(sizeof(void *) * 8),
                 (unsigned)ROUNDS) > 0, "header");
    exercise(0);
    exercise(1);
    check(printf("{\"complete\":true,\"nonce\":\"%s\"}\n", nonce) > 0 &&
          !fflush(stdout) && !ferror(stdout), "output");
    return 0;
}
