#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0600
#include <windows.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

enum { TRIALS = 12, CASES = 6, LIMIT = 4000 };

struct basic_info {
    LARGE_INTEGER remaining;
    BOOLEAN state;
};

struct observation {
    unsigned manual, scenario, round, initial, before, after, terminal;
    DWORD first, second, final;
    int64_t begin, end, remaining;
};

static struct observation rows[TRIALS * CASES * 2];
static LONG (WINAPI *query)(HANDLE, ULONG, void *, ULONG, ULONG *);

static void require(int ok, const char *step)
{
    if (ok) return;
    fprintf(stderr, "timer state failure %s %lu\n", step, GetLastError());
    ExitProcess(3);
}

static int64_t tick(void)
{
    LARGE_INTEGER t;
    require(QueryPerformanceCounter(&t) && t.QuadPart > 0, "clock");
    return t.QuadPart;
}

static unsigned state(HANDLE timer, int64_t *remaining)
{
    struct basic_info info = {0};
    ULONG len = 0;
    require(query(timer, 0, &info, sizeof(info), &len) == 0 && len == sizeof(info) && info.state <= 1, "query");
    if (remaining) *remaining = info.remaining.QuadPart;
    return info.state;
}

static void arm(HANDLE timer, LONGLONG span, LONG period)
{
    LARGE_INTEGER due;
    due.QuadPart = -span;
    require(SetWaitableTimer(timer, &due, period, NULL, NULL, FALSE), "set");
}

static DWORD poll(HANDLE *set)
{
    DWORD action = WaitForMultipleObjects(2, set, FALSE, 0);
    require(action == WAIT_TIMEOUT || action == WAIT_OBJECT_0 + 1, "unexpected index");
    return action;
}

static void observe(struct observation *r)
{
    HANDLE set[2];
    set[0] = CreateEventW(NULL, FALSE, FALSE, NULL);
    set[1] = CreateWaitableTimerW(NULL, r->manual, NULL);
    require(set[0] && set[1], "objects");
    require(poll(set) == WAIT_TIMEOUT && !state(set[1], NULL), "new timer");
    if (r->scenario) {
        ULONGLONG start = GetTickCount64();
        arm(set[1], 10000, r->scenario == 5 ? 60000 : 0);
        while (!state(set[1], NULL)) {
            require(GetTickCount64() - start < LIMIT, "first expiration");
            Sleep(1);
        }
    }
    r->initial = state(set[1], NULL);
    if (r->scenario == 4) require(poll(set) == WAIT_OBJECT_0 + 1, "consume first");
    r->begin = tick();
    if (r->scenario == 0 || r->scenario >= 3) arm(set[1], 600000000, 0);
    if (r->scenario == 2) require(CancelWaitableTimer(set[1]), "cancel expired");
    r->before = state(set[1], &r->remaining);
    r->first = poll(set);
    r->after = state(set[1], NULL);
    r->second = poll(set);
    require(CancelWaitableTimer(set[1]), "cancel");
    r->terminal = state(set[1], NULL);
    r->final = poll(set);
    r->end = tick();
    require(r->end >= r->begin && r->end - r->begin < 100000000, "control window");
    require(WaitForSingleObject(set[0], 0) == WAIT_TIMEOUT, "event");
    require(CloseHandle(set[0]) && CloseHandle(set[1]), "close");
}

int main(int argc, char **argv)
{
    char nonce[17];
    LARGE_INTEGER frequency;
    if (argc != 2 || strcmp(argv[1], "--observe")) return 2;
    require(GetEnvironmentVariableA("WAITALL_RUN_ID", nonce, sizeof(nonce)) == 16 &&
            strspn(nonce, "0123456789abcdef") == 16, "request");
    FARPROC p = GetProcAddress(GetModuleHandleW(L"ntdll.dll"), "NtQueryTimer");
    require(p && sizeof(p) == sizeof(query), "query entry");
    memcpy(&query, &p, sizeof(p));
    require(QueryPerformanceFrequency(&frequency) && frequency.QuadPart == 10000000, "clock frequency");
    unsigned count = 0;
    for (unsigned i = 0; i < TRIALS; ++i) {
        for (unsigned j = 0; j < CASES; ++j) {
            for (unsigned k = 0; k < 2; ++k) {
                struct observation *r = &rows[count++];
                r->manual = (i + k) % 2;
                r->scenario = (i + j) % CASES;
                r->round = i;
                observe(r);
            }
        }
    }
    require(printf("{\"nonce\":\"%s\",\"bits\":%u,\"frequency\":10000000,\"trials\":%d,\"cases\":%d}\n",
                   nonce, (unsigned)(sizeof(void *) * 8), TRIALS, CASES) > 0, "header");
    for (unsigned i = 0; i < count; ++i) {
        const struct observation *r = &rows[i];
        require(printf("{\"round\":%u,\"case\":%u,\"manual\":%u,\"initial\":%u,\"before\":%u,"
                       "\"first\":%lu,\"after\":%u,\"second\":%lu,\"terminal\":%u,\"final\":%lu,"
                       "\"begin\":%" PRId64 ",\"end\":%" PRId64 ",\"remaining\":%" PRId64 "}\n",
                       r->round, r->scenario, r->manual, r->initial, r->before, r->first, r->after, r->second,
                       r->terminal, r->final, r->begin, r->end, r->remaining) > 0, "record");
    }
    require(printf("{\"complete\":%u,\"nonce\":\"%s\"}\n", count, nonce) > 0 && !fflush(stdout) && !ferror(stdout), "done");
    return 0;
}
