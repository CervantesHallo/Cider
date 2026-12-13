#define _WIN32_WINNT 0x0600
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { MAX_WORKERS = 8, WARMUP = 256, ROUNDS = 4096, BLOCK = 16, STEP_MS = 4000 };

struct port_pair {
    HANDLE port[2];
    OVERLAPPED token[2];
    LONGLONG clock[4][ROUNDS];
};

struct worker {
    unsigned index;
    DWORD tid;
    HANDLE ready, finished;
    unsigned sent, received;
    LONGLONG first, last;
};

static struct port_pair channels[MAX_WORKERS / 2];
static struct worker workers[MAX_WORKERS];
static HANDLE go, retire;
static char nonce[17];
static HRESULT (WINAPI *set_name)(HANDLE, PCWSTR);

static void require(int valid, const char *name)
{
    if (valid) return;
    fprintf(stderr, "iocp failure %s %lu\n", name, GetLastError());
    ExitProcess(3);
}

static LONGLONG tick(void)
{
    LARGE_INTEGER now;
    require(QueryPerformanceCounter(&now) && now.QuadPart > 0, "clock");
    return now.QuadPart;
}

static ULONG_PTR key(unsigned lane, unsigned direction)
{
    return (ULONG_PTR)UINT64_C(0x169fabcd59a10000) | (lane << 4) | direction;
}

static void post(struct port_pair *pair, unsigned lane, unsigned direction, DWORD sequence)
{
    require(PostQueuedCompletionStatus(pair->port[direction], sequence, key(lane, direction),
                                        &pair->token[direction]) != 0, "post");
}

static LONGLONG receive(struct port_pair *pair, unsigned lane, unsigned direction, DWORD sequence, int measured)
{
    DWORD bytes = 0;
    ULONG_PTR packet_key = 0;
    OVERLAPPED *token = NULL;
    BOOL ok = GetQueuedCompletionStatus(pair->port[direction], &bytes, &packet_key, &token, STEP_MS);
    LONGLONG end = measured ? tick() : 0;
    require(ok && bytes == sequence && packet_key == key(lane, direction) &&
            token == &pair->token[direction], "dequeue");
    return end;
}

static void phase(struct worker *w, int measured)
{
    unsigned lane = w->index / 2;
    struct port_pair *pair = &channels[lane];
    unsigned count = measured ? ROUNDS : WARMUP;
    for (unsigned i = 0; i < count; ++i) {
        DWORD sequence = 1 + i + (measured ? WARMUP : 0);
        if (w->index % 2 == 0) {
            if (measured) pair->clock[0][i] = tick();
            post(pair, lane, 0, sequence);
            LONGLONG received = receive(pair, lane, 1, sequence, measured);
            if (measured) pair->clock[3][i] = received;
        } else {
            LONGLONG received = receive(pair, lane, 0, sequence, measured);
            if (measured) {
                pair->clock[1][i] = received;
                pair->clock[2][i] = tick();
            }
            post(pair, lane, 1, sequence);
        }
        ++w->sent;
        ++w->received;
    }
}

static DWORD WINAPI worker_main(void *context)
{
    struct worker *w = context;
    WCHAR wide[32];
    char text[32];
    int n = snprintf(text, sizeof(text), "cider-bind-%s-%u", nonce, w->index);
    require(n > 0 && (size_t)n < sizeof(text), "label length");
    for (int i = 0; i <= n; ++i) wide[i] = (unsigned char)text[i];
    require(SUCCEEDED(set_name(GetCurrentThread(), wide)), "label");
    w->tid = GetCurrentThreadId();
    phase(w, 0);
    require(SetEvent(w->ready) && WaitForSingleObject(go, 18000) == WAIT_OBJECT_0, "start");
    w->first = tick();
    phase(w, 1);
    w->last = tick();
    require(SetEvent(w->finished) && WaitForSingleObject(retire, 30000) == WAIT_OBJECT_0, "finish");
    return 0;
}

static void drain(struct port_pair *pair, unsigned direction)
{
    DWORD bytes = 0;
    ULONG_PTR packet_key = 0;
    OVERLAPPED *token = &pair->token[direction];
    require(!GetQueuedCompletionStatus(pair->port[direction], &bytes, &packet_key, &token, 0) &&
            GetLastError() == WAIT_TIMEOUT && !token, "empty port");
    require(CloseHandle(pair->port[direction]) != 0, "close port");
}

static void output(unsigned count, LONGLONG begin, LONGLONG end)
{
    for (unsigned j = 0; j < count; ++j) {
        struct worker *w = &workers[j];
        require(w->tid && w->sent == ROUNDS + WARMUP && w->received == w->sent &&
                begin <= w->first && w->first <= w->last && w->last <= end, "worker tally");
        for (unsigned k = 0; k < j; ++k) require(w->tid != workers[k].tid, "duplicate tid");
        require(printf("{\"type\":\"worker\",\"index\":%u,\"tid\":%lu,\"sent\":%u,\"received\":%u,"
                       "\"first\":%" PRId64 ",\"last\":%" PRId64 "}\n",
                       j, w->tid, w->sent, w->received, (int64_t)w->first, (int64_t)w->last) > 0, "worker output");
    }
    for (unsigned j = 0; j < count / 2; ++j) {
        struct port_pair *pair = &channels[j];
        for (unsigned i = 0; i < ROUNDS; i += BLOCK) {
            require(printf("{\"type\":\"ticks\",\"pair\":%u,\"index\":%u,\"values\":[", j, i) > 0, "block");
            for (unsigned k = i; k < i + BLOCK; ++k) {
                LONGLONG a = pair->clock[0][k], b = pair->clock[1][k];
                LONGLONG c = pair->clock[2][k], d = pair->clock[3][k];
                require(a >= workers[2*j].first && b >= workers[2*j+1].first &&
                        a <= b && b <= c && c <= d && c <= workers[2*j+1].last &&
                        d <= workers[2*j].last && (!k || pair->clock[3][k-1] <= a), "packet order");
                require(printf("%s[%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 "]",
                        k == i ? "" : ",", (int64_t)a, (int64_t)b, (int64_t)c, (int64_t)d) > 0, "sample");
            }
            require(puts("]}") >= 0, "end block");
        }
    }
    require(printf("{\"type\":\"complete\",\"packets\":%u,\"joined\":%u,\"empty\":%u}\n",
                   count * ROUNDS, count, count) > 0 && !fflush(stdout) && !ferror(stdout), "report");
}

int main(int argc, char **argv)
{
    LARGE_INTEGER frequency;
    HANDLE handles[MAX_WORKERS], ready[MAX_WORKERS], finished[MAX_WORKERS];
    if (argc != 3 || strcmp(argv[1], "--threads") ||
        (strcmp(argv[2], "2") && strcmp(argv[2], "4") && strcmp(argv[2], "8"))) return 2;
    unsigned count = (unsigned)(argv[2][0] - '0');
    require(GetEnvironmentVariableA("WAITALL_RUN_ID", nonce, sizeof(nonce)) == 16 &&
            strspn(nonce, "0123456789abcdef") == 16, "session");
    FARPROC proc = GetProcAddress(GetModuleHandleW(L"kernel32.dll"), "SetThreadDescription");
    require(proc && sizeof(proc) == sizeof(set_name), "thread naming");
    memcpy(&set_name, &proc, sizeof(proc));
    require(QueryPerformanceFrequency(&frequency) && frequency.QuadPart > 0, "frequency");
    go = CreateEventW(NULL, TRUE, FALSE, NULL);
    retire = CreateEventW(NULL, TRUE, FALSE, NULL);
    require(go && retire, "barriers");
    for (unsigned i = 0; i < count; ++i) {
        unsigned lane = i / 2, direction = i % 2;
        channels[lane].port[direction] = CreateIoCompletionPort(INVALID_HANDLE_VALUE, NULL, 0, 1);
        require(channels[lane].port[direction] != NULL, "create port");
        workers[i].index = i;
        ready[i] = workers[i].ready = CreateEventW(NULL, TRUE, FALSE, NULL);
        finished[i] = workers[i].finished = CreateEventW(NULL, TRUE, FALSE, NULL);
        require(ready[i] && finished[i], "events");
    }
    for (unsigned i = 0; i < count; ++i) {
        handles[i] = CreateThread(NULL, 0, worker_main, &workers[i], 0, NULL);
        require(handles[i] != NULL, "worker");
    }
    require(WaitForMultipleObjects(count, ready, TRUE, 12000) < count, "warmup");
    require(printf("{\"type\":\"batch-ready\",\"nonce\":\"%s\",\"bits\":%u,\"threads\":%u,"
                   "\"rounds\":%u,\"warmup\":%u,\"frequency\":%" PRId64 "}\n",
                   nonce, (unsigned)(sizeof(void *)*8), count, ROUNDS, WARMUP, (int64_t)frequency.QuadPart) > 0
            && !fflush(stdout) && !ferror(stdout), "start marker");
    Sleep(1800);
    LONGLONG begin = tick();
    require(SetEvent(go) && WaitForMultipleObjects(count, finished, TRUE, 24000) < count, "measurement");
    LONGLONG end = tick();
    require(printf("{\"type\":\"batch-end\",\"nonce\":\"%s\",\"begin\":%" PRId64 ",\"end\":%" PRId64 "}\n",
                   nonce, (int64_t)begin, (int64_t)end) > 0 && !fflush(stdout) && !ferror(stdout), "end marker");
    Sleep(1400);
    require(SetEvent(retire) && WaitForMultipleObjects(count, handles, TRUE, 5000) < count, "join");
    for (unsigned i = 0; i < count; ++i) {
        DWORD code = 1;
        require(GetExitCodeThread(handles[i], &code) && !code, "worker exit");
        require(CloseHandle(handles[i]) && CloseHandle(ready[i]) && CloseHandle(finished[i]), "close worker");
        drain(&channels[i/2], i%2);
    }
    require(CloseHandle(go) && CloseHandle(retire), "close barriers");
    output(count, begin, end);
    return 0;
}
