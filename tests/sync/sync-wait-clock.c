#define _WIN32_WINNT 0x0601
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdlib.h>
#include <string.h>

enum { LANES = 8, GROUPS = 3, SHAPES = 8, ROUNDS = 1024, WARMUP = 64, LIMIT = 15000 };
static const unsigned width[SHAPES] = {2,2,8,8,64,2,2,2};
static const unsigned any[SHAPES] = {1,0,1,0,1,1,1,1};
static const unsigned answer[SHAPES] = {258,258,7,0,258,1,1,1};
static LONG (WINAPI *wait_many)(ULONG, HANDLE *, ULONG, BOOLEAN, const LARGE_INTEGER *);
static HRESULT (WINAPI *label_thread)(HANDLE, PCWSTR);
static char nonce[33];

static void require(int ok, const char *what)
{
    if (ok) return;
    fprintf(stderr, "clock check failure %s %lu\n", what, GetLastError());
    ExitProcess(242);
}

static int64_t qpc(void)
{
    LARGE_INTEGER now;
    require(QueryPerformanceCounter(&now) && now.QuadPart > 0, "counter");
    return now.QuadPart;
}

static int64_t wall(void)
{
    FILETIME f;
    GetSystemTimeAsFileTime(&f);
    return ((int64_t)f.dwHighDateTime << 32) | f.dwLowDateTime;
}

static void closed(HANDLE object)
{
    require(CloseHandle(object), "close");
}

static HANDLE gate(int manual, int state)
{
    HANDLE h = CreateEventW(NULL, manual, state, NULL);
    require(h != NULL, "event");
    return h;
}

static DWORD WINAPI delayed(void *context)
{
    Sleep(12);
    return SetEvent((HANDLE)context) ? 0 : 1;
}

static void verify(void)
{
    const int64_t delay[] = {0,10000,156000,1000000};
    for (unsigned mode = 0; mode < 2; ++mode) {
        HANDLE event = gate(0, 0);
        HANDLE guard = mode ? gate(0, 0) : CreateSemaphoreW(NULL, 1, 1, NULL);
        HANDLE objects[2] = {guard, event};
        require(guard != NULL, "guard");
        for (unsigned i = 0; i < 7; ++i) {
            LARGE_INTEGER due;
            int64_t delta = delay[i > 3 ? i-3 : i];
            due.QuadPart = i > 3 ? wall()+delta : -delta;
            int64_t begin = qpc();
            LONG status = wait_many(2, objects, mode, FALSE, &due);
            int64_t end = qpc();
            require(status == WAIT_TIMEOUT && end >= begin, "unsignaled");
            require(WaitForSingleObject(event, 0) == WAIT_TIMEOUT, "empty after timeout");
            if (!mode) {
                LONG prev = -1;
                require(WaitForSingleObject(guard, 0) == WAIT_OBJECT_0 && ReleaseSemaphore(guard, 1, &prev)
                        && prev == 0, "failed wait all preserved permit");
            }
            require(printf("{\"mode\":%u,\"timeout\":%u,\"deadline\":%" PRId64
                           ",\"before\":%" PRId64 ",\"after\":%" PRId64 ",\"status\":%ld}\n",
                           mode, i, (int64_t)due.QuadPart, begin, end, status) > 0, "timeout record");
        }
        for (unsigned i = 0; i < 6; ++i) {
            HANDLE thread = NULL;
            LARGE_INTEGER due;
            due.QuadPart = i == 0 ? 0 : i == 1 ? 1 : i == 2 ? -30000000 :
                           i == 3 ? wall()+30000000 : INT64_MAX;
            if (i < 2) require(SetEvent(event), "already signaled");
            else {
                thread = CreateThread(NULL, 0, delayed, event, 0, NULL);
                require(thread != NULL, "signal worker");
            }
            int64_t begin = qpc();
            LONG status = wait_many(2, objects, mode, FALSE, i == 5 ? NULL : &due);
            int64_t end = qpc();
            require(status == (LONG)mode && end >= begin, "ready result");
            if (thread) {
                DWORD code;
                require(WaitForSingleObject(thread, LIMIT) == WAIT_OBJECT_0 && GetExitCodeThread(thread, &code)
                        && !code, "join signal worker");
                closed(thread);
            }
            require(WaitForSingleObject(event, 0) == WAIT_TIMEOUT &&
                    WaitForSingleObject(guard, 0) == WAIT_TIMEOUT, "consumed exactly once");
            if (!mode) {
                LONG prev = -1;
                require(ReleaseSemaphore(guard, 1, &prev) && !prev, "restore permit");
            }
            require(printf("{\"mode\":%u,\"ready\":%u,\"deadline\":%" PRId64
                           ",\"before\":%" PRId64 ",\"after\":%" PRId64 ",\"status\":%ld}\n",
                           mode, i, i == 5 ? (int64_t)0 : (int64_t)due.QuadPart, begin, end, status) > 0, "ready record");
        }
        closed(guard);
        closed(event);
    }
    require(puts("{\"joined\":8,\"timeout\":14,\"ready\":12}") >= 0, "verification footer");
}

struct series {
    int64_t first, last;
    uint32_t ticks[ROUNDS];
};
struct lane {
    DWORD tid;
    unsigned index;
    HANDLE go, done, created;
    struct series samples[GROUPS][SHAPES];
};
static struct lane workers[LANES];
static unsigned group, shape;
static HANDLE shutdown_event;

static void measure(HANDLE **sets, unsigned k, struct series *out)
{
    LARGE_INTEGER limit;
    limit.QuadPart = k == 5 ? -30000000 : k == 6 ? wall()+30000000 : 0;
    const LARGE_INTEGER *deadline = k == 7 ? NULL : &limit;
    unsigned n = out ? ROUNDS : WARMUP;
    if (out) out->first = qpc();
    for (unsigned r = 0; r < n; ++r) {
        int64_t a = qpc();
        LONG status = wait_many(width[k], sets[k], any[k], FALSE, deadline);
        int64_t b = qpc();
        require(status == (LONG)answer[k], "poll result");
        require(b >= a && b-a <= UINT32_MAX, "poll counter");
        if (out) out->ticks[r] = (uint32_t)(b-a);
    }
    if (out) out->last = qpc();
}

static DWORD WINAPI worker(void *arg)
{
    struct lane *l = arg;
    HANDLE empty[64], ready[8], hit8[8], hit2[2], partial[2];
    HANDLE *sets[SHAPES] = {empty,partial,hit8,ready,empty,hit2,hit2,hit2};
    char name[36];
    WCHAR wide[36];
    int size = snprintf(name, sizeof(name), "cider-bind-%.16s-%u", nonce, l->index);
    require(size > 0 && (size_t)size < sizeof(name), "label length");
    for (int i = 0; i <= size; ++i) wide[i] = (unsigned char)name[i];
    require(SUCCEEDED(label_thread(GetCurrentThread(), wide)), "label");
    l->tid = GetCurrentThreadId();
    for (unsigned i=0; i<64; ++i) empty[i]=gate(0,0);
    for (unsigned i=0; i<8; ++i) {
        ready[i]=gate(1,1);
        hit8[i] = i == 7 ? ready[i] : empty[i];
    }
    hit2[0]=empty[0];
    hit2[1]=ready[0];
    partial[0]=CreateSemaphoreW(NULL,1,1,NULL);
    partial[1]=empty[0];
    require(l->tid && partial[0], "lane state");
    for (unsigned k=0; k<SHAPES; ++k) measure(sets,k,NULL);
    require(SetEvent(l->created), "worker ready");
    HANDLE control[2] = {shutdown_event,l->go};
    unsigned finished = 0;
    for (;;) {
        DWORD next = WaitForMultipleObjects(2, control, FALSE, 45000);
        if (next == WAIT_OBJECT_0) break;
        unsigned g = group, k = shape;
        require(next == WAIT_OBJECT_0+1 && g<GROUPS && k<SHAPES && l->index<(2u<<g), "phase");
        require(finished/SHAPES+(l->index<2 ? 0 : l->index<4 ? 1 : 2)==g && finished%SHAPES==k, "order");
        measure(sets,k,&l->samples[g][k]);
        ++finished;
        require(SetEvent(l->done), "stage done");
    }
    require(finished==(l->index<2 ? 3u : l->index<4 ? 2u : 1u)*SHAPES, "all phases");
    require(WaitForSingleObject(partial[0],0)==WAIT_OBJECT_0 &&
            WaitForSingleObject(partial[0],0)==WAIT_TIMEOUT, "final permit");
    require(WaitForMultipleObjects(64,empty,FALSE,0)==WAIT_TIMEOUT &&
            WaitForMultipleObjects(8,ready,TRUE,0)==WAIT_OBJECT_0, "final events");
    closed(partial[0]);
    for (unsigned i=0; i<64; ++i) closed(empty[i]);
    for (unsigned i=0; i<8; ++i) closed(ready[i]);
    return 0;
}

static void benchmark(void)
{
    HANDLE ids[LANES], created[LANES], done[LANES];
    int64_t begin[GROUPS][SHAPES], end[GROUPS][SHAPES];
    shutdown_event=gate(1,0);
    for (unsigned i=0; i<LANES; ++i) {
        struct lane *l=&workers[i];
        l->index=i;
        l->go=gate(0,0);
        created[i]=l->created=gate(0,0);
        done[i]=l->done=gate(0,0);
        ids[i]=CreateThread(NULL,0,worker,l,0,NULL);
        require(ids[i]!=NULL, "worker");
    }
    require(WaitForMultipleObjects(LANES,created,TRUE,LIMIT)==WAIT_OBJECT_0, "create peers");
    for (unsigned g=0; g<=GROUPS; ++g) {
        require(printf("{\"edge\":%u,\"nonce\":\"%s\",\"stamp\":%" PRId64 "}\n",g,nonce,qpc())>0 &&
                !fflush(stdout), "counter marker");
        Sleep(1300);
        if (g==GROUPS) break;
        for (unsigned k=0; k<SHAPES; ++k) {
            group=g;
            shape=k;
            begin[g][k]=qpc();
            for (unsigned i=0; i<(2u<<g); ++i) require(SetEvent(workers[i].go), "start group");
            require(WaitForMultipleObjects(2u<<g,done,TRUE,LIMIT)==WAIT_OBJECT_0, "phase join");
            end[g][k]=qpc();
        }
    }
    require(SetEvent(shutdown_event) && WaitForMultipleObjects(LANES,ids,TRUE,LIMIT)==WAIT_OBJECT_0, "retire peers");
    for (unsigned i=0; i<LANES; ++i) {
        DWORD code=STILL_ACTIVE;
        require(GetExitCodeThread(ids[i],&code) && !code, "worker status");
        for (unsigned j=0; j<i; ++j) require(workers[j].tid!=workers[i].tid, "reused worker");
        closed(workers[i].created);
        closed(workers[i].go);
        closed(workers[i].done);
        closed(ids[i]);
    }
    closed(shutdown_event);
    for (unsigned g=0; g<GROUPS; ++g) {
        for (unsigned k=0; k<SHAPES; ++k) {
            require(printf("{\"n\":%u,\"shape\":%u,\"begin\":%" PRId64 ",\"end\":%" PRId64 "}\n",
                           2u<<g,k,begin[g][k],end[g][k])>0, "group");
            for (unsigned i=0; i<(2u<<g); ++i) {
                struct series *s=&workers[i].samples[g][k];
                require(printf("{\"tid\":%lu,\"first\":%" PRId64 ",\"last\":%" PRId64 ",\"ticks\":[",
                               workers[i].tid,s->first,s->last)>0, "worker bounds");
                for (unsigned j=0;j<ROUNDS;++j) require(printf("%s%" PRIu32,j ? "," : "",s->ticks[j])>0, "ticks");
                require(puts("]}")>=0, "end ticks");
            }
        }
    }
    require(printf("{\"joined\":8,\"waits\":%u,\"warmup\":%u}\n",14*ROUNDS*SHAPES,8*WARMUP*SHAPES)>0, "footer");
}

int main(int argc,char **argv)
{
    if (argc!=2 || (strcmp(argv[1],"--verify") && strcmp(argv[1],"--bench"))) return 2;
    int bench=!strcmp(argv[1],"--bench");
    LARGE_INTEGER frequency;
    require(QueryPerformanceFrequency(&frequency) && frequency.QuadPart==10000000, "frequency");
    require(GetEnvironmentVariableA("WAITALL_RUN_ID",nonce,sizeof(nonce))==32 &&
            strspn(nonce,"0123456789abcdef")==32, "nonce");
    FARPROC fn=GetProcAddress(GetModuleHandleW(L"ntdll.dll"),"NtWaitForMultipleObjects");
    require(fn && sizeof(fn)==sizeof(wait_many), "nt wait");
    memcpy(&wait_many,&fn,sizeof(fn));
    if (bench) {
        fn=GetProcAddress(GetModuleHandleW(L"kernel32.dll"),"SetThreadDescription");
        require(fn && sizeof(fn)==sizeof(label_thread), "thread label");
        memcpy(&label_thread,&fn,sizeof(fn));
    }
    require(printf("{\"type\":\"%s\",\"bits\":%u,\"frequency\":10000000,\"nonce\":\"%s\"}\n",
                   bench ? "bench" : "verify",(unsigned)(sizeof(void*)*8),nonce)>0 && !fflush(stdout), "start");
    if (bench) benchmark();
    else verify();
    require(!fflush(stdout) && !ferror(stdout), "complete");
    return 0;
}
