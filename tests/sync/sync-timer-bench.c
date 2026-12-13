#define _WIN32_WINNT 0x0600
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

enum { MAX_WORKERS = 8, ROUNDS = 2048, WARMUP = 64, BLOCK = 16, DUE = 10000, LIMIT = 4000 };

struct sample {
    int64_t arm, armed, wait, returned;
};

struct worker {
    DWORD tid;
    unsigned index, count[2], controls;
    HANDLE ready, finished, event, timers[2];
    int64_t first, last;
    struct sample samples[ROUNDS];
};

static struct worker workers[MAX_WORKERS];
static HANDLE start, retire;
static HRESULT (WINAPI *set_name)(HANDLE, PCWSTR);
static char nonce[17];

static void require(int ok, const char *step)
{
    if (ok) return;
    fprintf(stderr, "timer failure %s %lu\n", step, GetLastError());
    ExitProcess(3);
}

static int64_t tick(void)
{
    LARGE_INTEGER qpc;
    require(QueryPerformanceCounter(&qpc) && qpc.QuadPart > 0, "read clock");
    return qpc.QuadPart;
}

static void controls(struct worker *w, unsigned manual)
{
    HANDLE set[] = {w->event, w->timers[manual]};
    DWORD after = manual ? WAIT_OBJECT_0 + 1 : WAIT_TIMEOUT;
    LARGE_INTEGER due;
    due.QuadPart = -DUE;
    require(SetWaitableTimer(set[1], &due, 0, NULL, NULL, FALSE), "control timer");
    require(WaitForMultipleObjects(2, set, FALSE, LIMIT) == WAIT_OBJECT_0 + 1, "control index");
    require(WaitForMultipleObjects(2, set, FALSE, 0) == after, "reset state");
    require(SetEvent(set[0]) && WaitForMultipleObjects(2, set, FALSE, 0) == WAIT_OBJECT_0, "lowest index");
    require(WaitForMultipleObjects(2, set, FALSE, 0) == after, "auto event consumed");
    require(CancelWaitableTimer(set[1]) && WaitForMultipleObjects(2, set, FALSE, 0) == after, "cancel state");
    ++w->controls;
}

static void cycle(struct worker *w, unsigned i, int measured)
{
    unsigned manual = (i + w->index) % 2;
    HANDLE set[] = {w->event, w->timers[manual]};
    LARGE_INTEGER due;
    due.QuadPart = -DUE;
    struct sample sample;
    sample.arm = tick();
    BOOL ok = SetWaitableTimer(set[1], &due, 0, NULL, NULL, FALSE);
    sample.armed = tick();
    require(ok, "arm");
    sample.wait = tick();
    DWORD index = WaitForMultipleObjects(2, set, FALSE, LIMIT);
    sample.returned = tick();
    require(index == WAIT_OBJECT_0 + 1, "mixed wait");
    require(sample.arm <= sample.armed && sample.armed <= sample.wait &&
            sample.wait <= sample.returned && sample.arm < sample.returned, "timer clock");
    if (measured) {
        w->samples[i] = sample;
        ++w->count[manual];
    }
}

static DWORD WINAPI worker_main(void *context)
{
    struct worker *w = context;
    WCHAR label[32];
    char text[32];
    int n = snprintf(text, sizeof(text), "cider-bind-%s-%u", nonce, w->index);
    require(n > 0 && (size_t)n < sizeof(text), "name length");
    for (int i = 0; i <= n; ++i) label[i] = (unsigned char)text[i];
    require(SUCCEEDED(set_name(GetCurrentThread(), label)), "thread label");
    w->tid = GetCurrentThreadId();
    for (unsigned i = 0; i < 2; ++i) {
        HANDLE set[] = {w->event, w->timers[i]};
        require(WaitForMultipleObjects(2, set, FALSE, 0) == WAIT_TIMEOUT, "fresh state");
        controls(w, i);
    }
    for (unsigned i = 0; i < WARMUP; ++i) cycle(w, i, 0);
    require(SetEvent(w->ready) && WaitForSingleObject(start, 18000) == WAIT_OBJECT_0, "start gate");
    w->first = tick();
    for (unsigned i = 0; i < ROUNDS; ++i) cycle(w, i, 1);
    w->last = tick();
    require(SetEvent(w->finished) && WaitForSingleObject(retire, 30000) == WAIT_OBJECT_0, "end gate");
    require(WaitForSingleObject(w->event, 0) == WAIT_TIMEOUT, "ordinary state");
    require(WaitForSingleObject(w->timers[0], 0) == WAIT_TIMEOUT, "synchronization state");
    require(WaitForSingleObject(w->timers[1], 0) == WAIT_OBJECT_0, "manual state");
    for (unsigned i = 0; i < 2; ++i) controls(w, i);
    return 0;
}

static void output(unsigned count, int64_t begin, int64_t end)
{
    for (unsigned i = 0; i < count; ++i) {
        const struct worker *w = &workers[i];
        require(w->tid && begin <= w->first && w->first < w->last && w->last <= end, "worker bounds");
        for (unsigned j = 0; j < i; ++j) require(w->tid != workers[j].tid, "duplicate thread");
        require(w->count[0] == ROUNDS / 2 && w->count[1] == ROUNDS / 2 && w->controls == 4, "counts");
        require(printf("{\"type\":\"worker\",\"index\":%u,\"tid\":%lu,\"first\":%" PRId64 ",\"last\":%" PRId64
                       ",\"auto\":%u,\"manual\":%u,\"controls\":%u}\n", i, w->tid, w->first, w->last,
                       w->count[0], w->count[1], w->controls) > 0, "worker output");
    }
    for (unsigned i = 0; i < count; ++i) {
        const struct worker *w = &workers[i];
        int64_t previous = w->first;
        for (unsigned j = 0; j < ROUNDS; j += BLOCK) {
            require(printf("{\"type\":\"ticks\",\"worker\":%u,\"base\":%u,\"values\":[", i, j) > 0, "block");
            for (unsigned k = j; k < j + BLOCK; ++k) {
                const struct sample *s = &w->samples[k];
                require(previous <= s->arm && s->returned <= w->last, "sample bounds");
                require(printf("%s[%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 "]",
                               k == j ? "" : ",", s->arm, s->armed, s->wait, s->returned) > 0, "sample");
                previous = s->returned;
            }
            require(puts("]}") >= 0, "block output");
        }
    }
    require(printf("{\"type\":\"complete\",\"joined\":%u,\"waits\":%u}\n", count, count * ROUNDS) > 0 &&
            !fflush(stdout) && !ferror(stdout), "completion");
}

int main(int argc, char **argv)
{
    if (argc != 3 || strcmp(argv[1], "--threads") ||
        (strcmp(argv[2], "2") && strcmp(argv[2], "4") && strcmp(argv[2], "8"))) return 2;
    unsigned count = (unsigned)(argv[2][0] - '0');
    require(GetEnvironmentVariableA("WAITALL_RUN_ID", nonce, sizeof(nonce)) == 16 &&
            strspn(nonce, "0123456789abcdef") == 16, "session");
    FARPROC proc = GetProcAddress(GetModuleHandleW(L"kernel32.dll"), "SetThreadDescription");
    require(proc && sizeof(proc) == sizeof(set_name), "thread naming");
    memcpy(&set_name, &proc, sizeof(proc));
    LARGE_INTEGER freq;
    require(QueryPerformanceFrequency(&freq) && freq.QuadPart == 10000000, "QPC rate");
    HANDLE handles[MAX_WORKERS], ready[MAX_WORKERS], finished[MAX_WORKERS];
    start = CreateEventW(NULL, TRUE, FALSE, NULL);
    retire = CreateEventW(NULL, TRUE, FALSE, NULL);
    require(start && retire, "control gates");
    for (unsigned i = 0; i < count; ++i) {
        struct worker *w = &workers[i];
        w->index = i;
        ready[i] = w->ready = CreateEventW(NULL, TRUE, FALSE, NULL);
        finished[i] = w->finished = CreateEventW(NULL, TRUE, FALSE, NULL);
        w->event = CreateEventW(NULL, FALSE, FALSE, NULL);
        w->timers[0] = CreateWaitableTimerW(NULL, FALSE, NULL);
        w->timers[1] = CreateWaitableTimerW(NULL, TRUE, NULL);
        require(ready[i] && finished[i] && w->event && w->timers[0] && w->timers[1], "allocations");
        handles[i] = CreateThread(NULL, 0, worker_main, w, 0, NULL);
        require(handles[i] != NULL, "worker");
    }
    require(WaitForMultipleObjects(count, ready, TRUE, 12000) == WAIT_OBJECT_0, "warmup");
    require(printf("{\"type\":\"batch-ready\",\"workload\":\"timer\",\"nonce\":\"%s\",\"bits\":%u,"
                   "\"threads\":%u,\"frequency\":%" PRId64 ",\"due100ns\":%d,\"rounds\":%d,\"warmup\":%d}\n",
                   nonce, (unsigned)(8 * sizeof(void *)), count, (int64_t)freq.QuadPart, DUE, ROUNDS, WARMUP) > 0 &&
            !fflush(stdout), "start marker");
    Sleep(1800);
    int64_t begin = tick();
    require(SetEvent(start) && WaitForMultipleObjects(count, finished, TRUE, 24000) == WAIT_OBJECT_0, "measurement");
    int64_t end = tick();
    require(printf("{\"type\":\"batch-end\",\"nonce\":\"%s\",\"begin\":%" PRId64 ",\"end\":%" PRId64 "}\n",
                   nonce, begin, end) > 0 && !fflush(stdout), "end marker");
    Sleep(1400);
    require(SetEvent(retire) && WaitForMultipleObjects(count, handles, TRUE, 10000) == WAIT_OBJECT_0, "join");
    for (unsigned i = 0; i < count; ++i) {
        const struct worker *w = &workers[i];
        DWORD code = 1;
        require(GetExitCodeThread(handles[i], &code) && !code, "exit");
        require(CloseHandle(handles[i]) && CloseHandle(ready[i]) && CloseHandle(finished[i]) &&
                CloseHandle(w->event) && CloseHandle(w->timers[0]) && CloseHandle(w->timers[1]), "close worker");
    }
    require(CloseHandle(start) && CloseHandle(retire), "close gates");
    output(count, begin, end);
    return 0;
}
