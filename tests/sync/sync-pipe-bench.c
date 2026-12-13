#define _WIN32_WINNT 0x0600
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { MAX_WORKERS = 8, WARMUP = 256, ROUNDS = 4096, BLOCK = 16, STEP_MS = 4000 };

struct channel {
    HANDLE reader, writer, done, flushed;
    OVERLAPPED read;
    DWORD payload[16];
};

struct lane {
    struct channel stream[2];
    HANDLE primed;
    LONGLONG clock[4][ROUNDS];
};

struct worker {
    unsigned index;
    DWORD tid;
    HANDLE ready, finished, wait[3];
    unsigned sent, received, pending_reads, pending_writes, controls;
    LONGLONG first, last;
};

static struct lane channels[MAX_WORKERS / 2];
static struct worker workers[MAX_WORKERS];
static HANDLE go, retire;
static DWORD wait_index = 2;
static char nonce[17];
static HRESULT (WINAPI *set_name)(HANDLE, PCWSTR);

static void require(int valid, const char *name)
{
    if (valid) return;
    fprintf(stderr, "pipe failure %s %lu\n", name, GetLastError());
    ExitProcess(3);
}

static LONGLONG tick(void)
{
    LARGE_INTEGER now;
    require(QueryPerformanceCounter(&now) && now.QuadPart > 0, "clock");
    return now.QuadPart;
}

static void connect_channel(struct channel *p, unsigned index)
{
    char name[96];
    int n = snprintf(name, sizeof(name), "\\\\.\\pipe\\CiderBench_%s_%lu_%u", nonce, GetCurrentProcessId(), index);
    require(n > 0 && (size_t)n < sizeof(name), "pipe name");
    p->done = CreateEventW(NULL, TRUE, FALSE, NULL);
    p->flushed = CreateEventW(NULL, TRUE, FALSE, NULL);
    require(p->done && p->flushed, "completion events");
    p->reader = CreateNamedPipeA(name, PIPE_ACCESS_INBOUND | FILE_FLAG_FIRST_PIPE_INSTANCE | FILE_FLAG_OVERLAPPED,
                                 PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE | PIPE_WAIT, 1, 4096, 4096, STEP_MS, NULL);
    require(p->reader != INVALID_HANDLE_VALUE, "server");
    OVERLAPPED connect = {0};
    connect.hEvent = p->done;
    require(!ConnectNamedPipe(p->reader, &connect) && GetLastError() == ERROR_IO_PENDING, "connect pending");
    p->writer = CreateFileA(name, GENERIC_WRITE, 0, NULL, OPEN_EXISTING, FILE_FLAG_OVERLAPPED, NULL);
    require(p->writer != INVALID_HANDLE_VALUE, "client");
    DWORD bytes = 0;
    require(WaitForSingleObject(p->done, STEP_MS) == WAIT_OBJECT_0 &&
            GetOverlappedResult(p->reader, &connect, &bytes, FALSE) && ResetEvent(p->done), "connect");
}

static void verify_controls(struct worker *w)
{
    LARGE_INTEGER due;
    due.QuadPart = -10000;
    require(WaitForMultipleObjects(3, w->wait, FALSE, 0) == WAIT_TIMEOUT, "idle");
    require(SetEvent(w->wait[0]) && WaitForMultipleObjects(3, w->wait, FALSE, STEP_MS) == WAIT_OBJECT_0, "event index");
    require(SetWaitableTimer(w->wait[1], &due, 0, NULL, NULL, FALSE) &&
            WaitForMultipleObjects(3, w->wait, FALSE, STEP_MS) == WAIT_OBJECT_0 + 1, "timer index");
    require(WaitForMultipleObjects(3, w->wait, FALSE, 0) == WAIT_TIMEOUT, "reset controls");
    ++w->controls;
}

static void prepare_read(struct worker *w, struct channel *p)
{
    memset(&p->read, 0, sizeof(p->read));
    memset(p->payload, 0, sizeof(p->payload));
    p->read.hEvent = p->done;
    require(ResetEvent(p->done), "arm event");
    require(!ReadFile(p->reader, p->payload, sizeof(p->payload), NULL, &p->read) &&
            GetLastError() == ERROR_IO_PENDING, "arm read");
    ++w->pending_reads;
}

static void content(DWORD data[16], unsigned source, unsigned sequence)
{
    for (unsigned i = 0; i < 16; ++i)
        data[i] = 0xc1470000u ^ (i * 0x9e3779b9u) ^ (source << 24) ^ sequence;
}

static LONGLONG transmit(struct worker *w, struct channel *p, unsigned sequence, int measured)
{
    DWORD data[16], written = 0;
    OVERLAPPED op = {0};
    op.hEvent = p->flushed;
    content(data, w->index, sequence);
    require(ResetEvent(op.hEvent), "write event");
    LONGLONG t = measured ? tick() : 0;
    if (!WriteFile(p->writer, data, sizeof(data), NULL, &op)) {
        require(GetLastError() == ERROR_IO_PENDING, "start write");
        ++w->pending_writes;
        require(WaitForSingleObject(op.hEvent, STEP_MS) == WAIT_OBJECT_0, "wait write");
    }
    require(GetOverlappedResult(p->writer, &op, &written, FALSE) && written == sizeof(data), "write result");
    ++w->sent;
    return t;
}

static LONGLONG collect(struct worker *w, struct channel *p, unsigned sequence, int measured)
{
    DWORD expected[16], bytes = 0;
    DWORD index = WaitForMultipleObjects(wait_index + 1, w->wait + 2 - wait_index, FALSE, STEP_MS);
    LONGLONG t = measured ? tick() : 0;
    require(index == WAIT_OBJECT_0 + wait_index, "read index");
    require(GetOverlappedResult(p->reader, &p->read, &bytes, FALSE) && bytes == sizeof(expected), "read result");
    content(expected, w->index ^ 1u, sequence);
    require(!memcmp(expected, p->payload, sizeof(expected)), "read payload");
    ++w->received;
    return t;
}

static void phase(struct worker *w, int measured)
{
    unsigned side = w->index % 2;
    struct lane *pair = &channels[w->index / 2];
    struct channel *in = &pair->stream[1 - side], *out = &pair->stream[side];
    unsigned count = measured ? ROUNDS : WARMUP;
    if (side) {
        prepare_read(w, in);
        require(SetEvent(pair->primed), "reader prepared");
    } else {
        require(WaitForSingleObject(pair->primed, STEP_MS) == WAIT_OBJECT_0, "reader gate");
    }
    for (unsigned i = 0; i < count; ++i) {
        unsigned seq = 1 + i + (measured ? WARMUP : 0);
        LONGLONG sent, received;
        if (!side) {
            prepare_read(w, in);
            sent = transmit(w, out, seq, measured);
            received = collect(w, in, seq, measured);
        } else {
            received = collect(w, in, seq, measured);
            if (i + 1 < count) prepare_read(w, in);
            sent = transmit(w, out, seq, measured);
        }
        if (measured) {
            pair->clock[2 * side][i] = sent;
            pair->clock[3 - 2 * side][i] = received;
        }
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
    verify_controls(w);
    phase(w, 0);
    require(SetEvent(w->ready) && WaitForSingleObject(go, 18000) == WAIT_OBJECT_0, "start");
    w->first = tick();
    phase(w, 1);
    w->last = tick();
    require(SetEvent(w->finished) && WaitForSingleObject(retire, 30000) == WAIT_OBJECT_0, "finish");
    require(ResetEvent(w->wait[2]), "clear last read");
    verify_controls(w);
    return 0;
}

static void finish(struct worker *w)
{
    struct lane *pair = &channels[w->index / 2];
    struct channel *p = &pair->stream[w->index % 2];
    DWORD remaining = 0;
    require(PeekNamedPipe(p->reader, NULL, 0, NULL, &remaining, NULL) && !remaining, "empty");
    require(CloseHandle(p->writer) && CloseHandle(p->reader) && CloseHandle(p->done) && CloseHandle(p->flushed), "pipe close");
    require(CloseHandle(w->wait[0]) && CloseHandle(w->wait[1]), "control close");
    if (w->index % 2) require(CloseHandle(pair->primed), "gate close");
}

static void output(unsigned count, LONGLONG begin, LONGLONG end)
{
    for (unsigned j = 0; j < count; ++j) {
        struct worker *w = &workers[j];
        require(w->tid && w->sent == ROUNDS + WARMUP && w->received == w->sent &&
                w->pending_reads == w->received && w->controls == 2 &&
                begin <= w->first && w->first <= w->last && w->last <= end, "worker tally");
        for (unsigned k = 0; k < j; ++k) require(w->tid != workers[k].tid, "duplicate tid");
        require(printf("{\"type\":\"worker\",\"index\":%u,\"tid\":%lu,\"sent\":%u,\"received\":%u,"
                       "\"pendingReads\":%u,\"pendingWrites\":%u,\"controls\":%u,"
                       "\"first\":%" PRId64 ",\"last\":%" PRId64 "}\n",
                       j, w->tid, w->sent, w->received,
                       w->pending_reads, w->pending_writes, w->controls, (int64_t)w->first, (int64_t)w->last) > 0, "worker output");
    }
    for (unsigned j = 0; j < count / 2; ++j) {
        struct lane *pair = &channels[j];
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
    if (argc == 4 && !strcmp(argv[3], "--completion-only")) wait_index = 0;
    else if (argc != 3) return 2;
    if (strcmp(argv[1], "--threads") ||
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
        if (!direction) {
            channels[lane].primed = CreateEventW(NULL, FALSE, FALSE, NULL);
            require(channels[lane].primed != NULL, "prime");
        }
        connect_channel(&channels[lane].stream[direction], i);
        workers[i].index = i;
        workers[i].wait[0] = CreateEventW(NULL, FALSE, FALSE, NULL);
        workers[i].wait[1] = CreateWaitableTimerW(NULL, FALSE, NULL);
        require(workers[i].wait[0] && workers[i].wait[1], "controls");
        ready[i] = workers[i].ready = CreateEventW(NULL, TRUE, FALSE, NULL);
        finished[i] = workers[i].finished = CreateEventW(NULL, TRUE, FALSE, NULL);
        require(ready[i] && finished[i], "events");
    }
    for (unsigned i = 0; i < count; ++i) {
        workers[i].wait[2] = channels[i / 2].stream[1 - i % 2].done;
        handles[i] = CreateThread(NULL, 0, worker_main, &workers[i], 0, NULL);
        require(handles[i] != NULL, "worker");
    }
    require(WaitForMultipleObjects(count, ready, TRUE, 12000) == WAIT_OBJECT_0, "warmup");
    require(printf("{\"type\":\"batch-ready\",\"nonce\":\"%s\",\"bits\":%u,\"threads\":%u,"
                   "\"workload\":\"pipe\",\"bytes\":64,\"waitIndex\":%lu,\"rounds\":%u,\"warmup\":%u,\"frequency\":%" PRId64 "}\n",
                   nonce, (unsigned)(sizeof(void *)*8), count, wait_index, ROUNDS, WARMUP, (int64_t)frequency.QuadPart) > 0
            && !fflush(stdout) && !ferror(stdout), "start marker");
    Sleep(1800);
    LONGLONG begin = tick();
    require(SetEvent(go) && WaitForMultipleObjects(count, finished, TRUE, 24000) == WAIT_OBJECT_0, "measurement");
    LONGLONG end = tick();
    require(printf("{\"type\":\"batch-end\",\"nonce\":\"%s\",\"begin\":%" PRId64 ",\"end\":%" PRId64 "}\n",
                   nonce, (int64_t)begin, (int64_t)end) > 0 && !fflush(stdout) && !ferror(stdout), "end marker");
    Sleep(1400);
    require(SetEvent(retire) && WaitForMultipleObjects(count, handles, TRUE, 5000) == WAIT_OBJECT_0, "join");
    for (unsigned i = 0; i < count; ++i) {
        DWORD code = 1;
        require(GetExitCodeThread(handles[i], &code) && !code, "worker exit");
        require(CloseHandle(handles[i]) && CloseHandle(ready[i]) && CloseHandle(finished[i]), "close worker");
        finish(&workers[i]);
    }
    require(CloseHandle(go) && CloseHandle(retire), "close barriers");
    output(count, begin, end);
    return 0;
}
