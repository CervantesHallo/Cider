#define _WIN32_WINNT 0x0600
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

enum { N = 8, THREAD_ROUNDS = 512, PROCESS_ROUNDS = 16, TIMEOUT = 6000 };

struct passage {
    LONG round, parent, target, published;
    int64_t entered, leaving;
};

struct result {
    DWORD target;
    int64_t create, created, entered, ready, release, leaving, joined, closed;
    int64_t before[N], returned[N];
};

struct waiter {
    DWORD id;
    unsigned index;
    HANDLE start, ready, event, done;
};

static struct result results[3][THREAD_ROUNDS], warmup;
static struct waiter waiters[N];
static struct result *active;
static struct passage *shared;
static char nonce[17];
static char names[3][80];
static HANDLE child_ready, release_child, retire, target;
static LONG ticket;
static int process_mode;
static HRESULT (WINAPI *label)(HANDLE, PCWSTR);

static void check(int ok, const char *where)
{
    if (ok) return;
    fprintf(stderr, "handle failure %s %lu\n", where, GetLastError());
    ExitProcess(250);
}

static int64_t tick(void)
{
    LARGE_INTEGER t;
    check(QueryPerformanceCounter(&t) && t.QuadPart > 0, "clock");
    return t.QuadPart;
}

static DWORD target_main(void)
{
    LONG round = shared->round;
    DWORD id = process_mode ? GetCurrentProcessId() : GetCurrentThreadId();
    check(round > 0 && shared->parent > 0 && (process_mode ? shared->parent != (LONG)GetCurrentProcessId()
                                                        : shared->parent == (LONG)GetCurrentProcessId()), "identity");
    check(InterlockedCompareExchange(&shared->target, (LONG)id, 0) == 0, "claimed");
    shared->entered = tick();
    check(SetEvent(child_ready) && WaitForSingleObject(release_child, TIMEOUT) == WAIT_OBJECT_0, "target gate");
    check(shared->round == round, "generation");
    shared->leaving = tick();
    InterlockedExchange(&shared->published, round);
    return 1 + (DWORD)round % 239;
}

static DWORD WINAPI thread_main(void *unused)
{
    (void)unused;
    return target_main();
}

static void abort_spawn(PROCESS_INFORMATION *pi, HANDLE job, DWORD reason)
{
    BOOL terminated = TerminateProcess(pi->hProcess, 251);
    DWORD error = terminated ? ERROR_SUCCESS : GetLastError();
    DWORD result = WaitForSingleObject(pi->hProcess, TIMEOUT);
    DWORD status = STILL_ACTIVE;
    check(result == WAIT_OBJECT_0, "unassigned child still running");
    check(GetExitCodeProcess(pi->hProcess, &status) && status != STILL_ACTIVE, "unassigned child exit");
    check(CloseHandle(pi->hThread) && CloseHandle(pi->hProcess) && CloseHandle(job), "unassigned child close");
    if (!terminated) {
        SetLastError(error);
        check(0, "unassigned child terminate");
    }
    SetLastError(reason);
    check(0, "assign");
}

static int child(void)
{
    HANDLE section = OpenFileMappingA(FILE_MAP_ALL_ACCESS, FALSE, names[0]);
    check(section != NULL, "mapping");
    shared = MapViewOfFile(section, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(*shared));
    child_ready = OpenEventA(EVENT_MODIFY_STATE, FALSE, names[1]);
    release_child = OpenEventA(SYNCHRONIZE, FALSE, names[2]);
    check(shared && child_ready && release_child, "child objects");
    return (int)target_main();
}

static DWORD WINAPI waiter_main(void *data)
{
    struct waiter *w = data;
    unsigned i = w->index;
    char s[32];
    WCHAR name[32];
    int n = snprintf(s, sizeof(s), "cider-bind-%s-%u", nonce, i);
    check(n > 0 && (size_t)n < sizeof(s), "name length");
    for (int k = 0; k <= n; ++k) name[k] = (unsigned char)s[k];
    check(SUCCEEDED(label(GetCurrentThread(), name)), "name");
    w->id = GetCurrentThreadId();
    check(SetEvent(w->ready), "waiter ready");
    HANDLE gates[2] = {retire, w->start};
    for (;;) {
        DWORD next = WaitForMultipleObjects(2, gates, FALSE, 55000);
        if (next == WAIT_OBJECT_0) break;
        check(next == WAIT_OBJECT_0 + 1, "waiter gate");
        HANDLE set[2] = {w->event, target};
        struct result *r = active;
        check(WaitForMultipleObjects(2, set, FALSE, 0) == WAIT_TIMEOUT, "initial state");
        check(SetEvent(w->ready), "armed");
        r->before[i] = tick();
        DWORD result = WaitForMultipleObjects(2, set, FALSE, TIMEOUT);
        r->returned[i] = tick();
        check(result == WAIT_OBJECT_0 + 1, "target index");
        check(WaitForSingleObject(w->event, 0) == WAIT_TIMEOUT && SetEvent(w->event), "ordinary");
        check(WaitForMultipleObjects(2, set, FALSE, 0) == WAIT_OBJECT_0, "priority");
        check(WaitForMultipleObjects(2, set, FALSE, 0) == WAIT_OBJECT_0 + 1, "sticky target");
        check(SetEvent(w->done), "done");
    }
    return 0;
}

static void run(struct result *r, unsigned count, HANDLE *ready, HANDLE *finished, const WCHAR *exe)
{
    PROCESS_INFORMATION pi = {0};
    HANDLE job = NULL;
    WCHAR command[] = L"handle-bench.exe --child";
    STARTUPINFOW info = {0};
    info.cb = sizeof(info);
    memset(shared, 0, sizeof(*shared));
    shared->round = ++ticket;
    shared->parent = (LONG)GetCurrentProcessId();
    active = r;
    if (process_mode) {
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits = {0};
        limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
        job = CreateJobObjectW(NULL, NULL);
        check(job && SetInformationJobObject(job, JobObjectExtendedLimitInformation, &limits, sizeof(limits)), "job");
        r->create = tick();
        BOOL ok = CreateProcessW(exe, command, NULL, NULL, FALSE, CREATE_SUSPENDED, NULL, NULL, &info, &pi);
        r->created = tick();
        check(ok, "spawn");
        if (!AssignProcessToJobObject(job, pi.hProcess)) abort_spawn(&pi, job, GetLastError());
        target = pi.hProcess;
        r->target = pi.dwProcessId;
        check(ResumeThread(pi.hThread) == 1, "child resume");
    } else {
        r->create = tick();
        target = CreateThread(NULL, 0, thread_main, NULL, CREATE_SUSPENDED, &r->target);
        r->created = tick();
        check(target && ResumeThread(target) == 1, "thread resume");
    }
    check(WaitForSingleObject(child_ready, TIMEOUT) == WAIT_OBJECT_0, "target ready");
    r->ready = tick();
    r->entered = shared->entered;
    check(r->target && (DWORD)shared->target == r->target, "wrong target");
    for (unsigned i = 0; i < count; ++i) check(SetEvent(waiters[i].start), "dispatch");
    check(WaitForMultipleObjects(count, ready, TRUE, TIMEOUT) == WAIT_OBJECT_0, "all armed");
    r->release = tick();
    check(SetEvent(release_child), "release");
    check(WaitForMultipleObjects(count, finished, TRUE, TIMEOUT) == WAIT_OBJECT_0, "all finished");
    DWORD code = STILL_ACTIVE;
    check(WaitForSingleObject(target, 0) == WAIT_OBJECT_0, "exit");
    check(process_mode ? GetExitCodeProcess(target, &code) : GetExitCodeThread(target, &code), "exit status");
    check(code == 1 + (DWORD)ticket % 239 && InterlockedCompareExchange(&shared->published, 0, 0) == ticket, "target generation");
    r->leaving = shared->leaving;
    r->joined = tick();
    if (process_mode) check(CloseHandle(pi.hThread) && CloseHandle(job), "child close");
    check(CloseHandle(target), "close target");
    r->closed = tick();
    check(r->create <= r->created && r->created <= r->entered && r->entered <= r->ready &&
          r->ready <= r->release && r->release <= r->leaving && r->joined <= r->closed, "target order");
    for (unsigned i = 0; i < count; ++i)
        check(r->ready <= r->before[i] && r->before[i] <= r->returned[i] &&
              r->leaving <= r->returned[i] && r->returned[i] <= r->joined, "wait order");
}

static void output(unsigned rounds)
{
    for (unsigned j = 0; j < 3; ++j) {
        unsigned count = 2u << j;
        for (unsigned k = 0; k < rounds; ++k) {
            struct result *r = &results[j][k];
            check(printf("{\"n\":%u,\"round\":%u,\"id\":%lu,\"ticks\":[%" PRId64 ",%" PRId64 ",%" PRId64
                         ",%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 "],\"waiters\":[",
                         count, k, r->target, r->create, r->created, r->entered, r->ready, r->release,
                         r->leaving, r->joined, r->closed) > 0, "result");
            for (unsigned i = 0; i < count; ++i)
                check(printf("%s[%lu,%" PRId64 ",%" PRId64 "]", i ? "," : "", waiters[i].id, r->before[i],
                             r->returned[i]) > 0, "samples");
            check(puts("]}") >= 0, "end row");
        }
    }
    check(printf("{\"joined\":8,\"targets\":%u,\"waits\":%u,\"ticket\":%ld}\n", 3 * rounds, 14 * rounds, ticket) > 0 &&
          !fflush(stdout) && !ferror(stdout), "footer");
}

int main(int argc, char **argv)
{
    if (argc != 2 || (strcmp(argv[1], "--thread") && strcmp(argv[1], "--process") && strcmp(argv[1], "--child"))) return 2;
    process_mode = !!strcmp(argv[1], "--thread");
    LARGE_INTEGER rate;
    check(QueryPerformanceFrequency(&rate) && rate.QuadPart == 10000000, "frequency");
    check(GetEnvironmentVariableA("WAITALL_RUN_ID", nonce, sizeof(nonce)) == 16 &&
          strspn(nonce, "0123456789abcdef") == 16, "nonce");
    for (int i = 0; i < 3; ++i) {
        int n = snprintf(names[i], sizeof(names[i]), "Local\\CiderHandles_%s_%d", nonce, i);
        check(n > 0 && (size_t)n < sizeof(names[i]), "object name");
    }
    if (!strcmp(argv[1], "--child")) return child();
    FARPROC proc = GetProcAddress(GetModuleHandleW(L"kernel32.dll"), "SetThreadDescription");
    check(proc && sizeof(label) == sizeof(proc), "thread label");
    memcpy(&label, &proc, sizeof(proc));
    WCHAR exe[MAX_PATH];
    DWORD len = GetModuleFileNameW(NULL, exe, MAX_PATH);
    check(len && len < MAX_PATH, "executable");
    HANDLE section = CreateFileMappingA(INVALID_HANDLE_VALUE, NULL, PAGE_READWRITE, 0, sizeof(*shared), names[0]);
    check(section && GetLastError() != ERROR_ALREADY_EXISTS, "new mapping");
    shared = MapViewOfFile(section, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(*shared));
    child_ready = CreateEventA(NULL, FALSE, FALSE, names[1]);
    check(child_ready && GetLastError() != ERROR_ALREADY_EXISTS, "ready");
    release_child = CreateEventA(NULL, FALSE, FALSE, names[2]);
    check(shared && release_child && GetLastError() != ERROR_ALREADY_EXISTS, "release gate");
    retire = CreateEventW(NULL, TRUE, FALSE, NULL);
    check(retire != NULL, "retire");
    HANDLE threads[N], ready[N], finished[N];
    for (unsigned i = 0; i < N; ++i) {
        struct waiter *w = &waiters[i];
        w->index = i;
        w->start = CreateEventW(NULL, FALSE, FALSE, NULL);
        ready[i] = w->ready = CreateEventW(NULL, FALSE, FALSE, NULL);
        finished[i] = w->done = CreateEventW(NULL, FALSE, FALSE, NULL);
        w->event = CreateEventW(NULL, FALSE, FALSE, NULL);
        check(w->start && w->ready && w->done && w->event, "events");
        threads[i] = CreateThread(NULL, 0, waiter_main, w, 0, NULL);
        check(threads[i] != NULL, "waiter");
    }
    check(WaitForMultipleObjects(N, ready, TRUE, TIMEOUT) == WAIT_OBJECT_0, "all ready");
    unsigned rounds = process_mode ? PROCESS_ROUNDS : THREAD_ROUNDS;
    unsigned warm = process_mode ? 1 : 8;
    for (unsigned i = 0; i < warm; ++i) run(&warmup, N, ready, finished, exe);
    check(printf("{\"type\":\"batch-ready\",\"nonce\":\"%s\",\"bits\":%u,\"frequency\":10000000,"
                 "\"kind\":\"%s\",\"rounds\":%u,\"warmup\":%u,\"threads\":8}\n",
                 nonce, (unsigned)(sizeof(void *) * 8), process_mode ? "process" : "thread", rounds, warm) > 0 &&
          !fflush(stdout), "start marker");
    Sleep(1800);
    int64_t begin = tick();
    for (unsigned j = 0; j < 3; ++j)
        for (unsigned i = 0; i < rounds; ++i) run(&results[j][i], 2u << j, ready, finished, exe);
    int64_t end = tick();
    check(printf("{\"type\":\"batch-end\",\"nonce\":\"%s\",\"begin\":%" PRId64 ",\"end\":%" PRId64 "}\n",
                 nonce, begin, end) > 0 && !fflush(stdout), "end marker");
    Sleep(1400);
    check(SetEvent(retire) && WaitForMultipleObjects(N, threads, TRUE, TIMEOUT) == WAIT_OBJECT_0, "join");
    for (unsigned i = 0; i < N; ++i) {
        DWORD code;
        struct waiter *w = &waiters[i];
        check(GetExitCodeThread(threads[i], &code) && !code && w->id, "exit waiter");
        for (unsigned k = 0; k < i; ++k) check(waiters[k].id != w->id, "duplicate TID");
        check(CloseHandle(w->start) && CloseHandle(w->ready) && CloseHandle(w->done) &&
              CloseHandle(w->event) && CloseHandle(threads[i]), "close waiter");
    }
    check(UnmapViewOfFile(shared) && CloseHandle(section) && CloseHandle(child_ready) &&
          CloseHandle(release_child) && CloseHandle(retire), "close controls");
    output(rounds);
    return 0;
}
