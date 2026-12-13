#define COBJMACROS
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0601
#include <windows.h>
#include <mmsystem.h>
#include <dsound.h>
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
#include <string.h>

enum { PHASES = 8, SLOTS = 16384, WIDTH = 1280, HEIGHT = 720 };
struct sample {
    int64_t start, middle, end;
    DWORD play[2], write[2];
};
struct phase {
    int64_t begin, trigger, playing, finished, end;
    unsigned mask, frames;
};
static struct sample points[SLOTS];
static struct phase phases[PHASES];
static IDirectSoundBuffer *lines[3];
static HANDLE ready;
static LONG stop;
static unsigned count;

static void check(int ok, const char *action)
{
    if (ok) return;
    fprintf(stderr, "transition-failure %s %lu\n",action,GetLastError());
    ExitProcess(192);
}

static int64_t now(void)
{
    LARGE_INTEGER t;
    check(QueryPerformanceCounter(&t) && t.QuadPart>0,"clock");
    return t.QuadPart;
}

static IDirectSoundBuffer *silent(IDirectSound *device, DWORD rate, WORD channels, unsigned ms)
{
    WAVEFORMATEX fmt={0};
    fmt.wFormatTag=WAVE_FORMAT_PCM;
    fmt.nSamplesPerSec=rate;
    fmt.nChannels=channels;
    fmt.wBitsPerSample=16;
    fmt.nBlockAlign=channels*2;
    fmt.nAvgBytesPerSec=rate*fmt.nBlockAlign;
    DSBUFFERDESC config={0};
    config.dwSize=sizeof(config);
    config.dwFlags=DSBCAPS_GETCURRENTPOSITION2|DSBCAPS_LOCSOFTWARE|DSBCAPS_GLOBALFOCUS;
    config.dwBufferBytes=rate*ms/1000*fmt.nBlockAlign;
    config.lpwfxFormat=&fmt;
    IDirectSoundBuffer *buffer=NULL;
    check(SUCCEEDED(IDirectSound_CreateSoundBuffer(device,&config,&buffer,NULL)) && buffer,"buffer");
    void *a=NULL,*b=NULL;
    DWORD one=0,two=0;
    check(SUCCEEDED(IDirectSoundBuffer_Lock(buffer,0,config.dwBufferBytes,&a,&one,&b,&two,0))
          && a && one+two==config.dwBufferBytes && (!two || b),"lock");
    memset(a,0,one);
    if (two) memset(b,0,two);
    check(SUCCEEDED(IDirectSoundBuffer_Unlock(buffer,a,one,b,two)),"unlock");
    check(SUCCEEDED(IDirectSoundBuffer_SetCurrentPosition(buffer,0)),"reset");
    return buffer;
}

static DWORD WINAPI sample_positions(void *arg)
{
    (void)arg;
    while (!InterlockedCompareExchange(&stop,0,0)) {
        check(count<SLOTS,"capacity");
        struct sample *p=&points[count];
        p->start=now();
        check(SUCCEEDED(IDirectSoundBuffer_GetCurrentPosition(lines[0],&p->play[0],&p->write[0])),"music cursor");
        p->middle=now();
        check(SUCCEEDED(IDirectSoundBuffer_GetCurrentPosition(lines[1],&p->play[1],&p->write[1])),"voice cursor");
        p->end=now();
        if (++count==1) check(SetEvent(ready),"first sample");
        Sleep(2);
    }
    return 0;
}

static HBITMAP surface(HDC dc)
{
    BITMAPINFO info={0};
    void *pixels=NULL;
    info.bmiHeader.biSize=sizeof(BITMAPINFOHEADER);
    info.bmiHeader.biWidth=WIDTH;
    info.bmiHeader.biHeight=-HEIGHT;
    info.bmiHeader.biPlanes=1;
    info.bmiHeader.biBitCount=32;
    info.bmiHeader.biCompression=BI_RGB;
    HBITMAP bmp=CreateDIBSection(dc,&info,DIB_RGB_COLORS,&pixels,NULL,0);
    check(bmp && pixels,"DIB");
    return bmp;
}

static void advance(int64_t target)
{
    while (now()<target) Sleep(1);
}

int main(int argc,char **argv)
{
    if (argc!=2 || strcmp(argv[1],"--silent")) return 2;
    char nonce[17];
    check(GetEnvironmentVariableA("WAITALL_RUN_ID",nonce,sizeof(nonce))==16 &&
          strspn(nonce,"0123456789abcdef")==16,"run");
    LARGE_INTEGER hz;
    check(QueryPerformanceFrequency(&hz) && hz.QuadPart==10000000,"frequency");
    HDC dc[2];
    HBITMAP bmp[2],original[2];
    for (unsigned i=0;i<2;++i) {
        dc[i]=CreateCompatibleDC(NULL);
        check(dc[i]!=NULL,"memory DC");
        bmp[i]=surface(dc[i]);
        original[i]=SelectObject(dc[i],bmp[i]);
        check(original[i] && original[i]!=HGDI_ERROR,"select");
    }
    IDirectSound *device=NULL;
    check(SUCCEEDED(DirectSoundCreate(NULL,&device,NULL)) && device,"DirectSoundCreate");
    check(SUCCEEDED(IDirectSound_SetCooperativeLevel(device,GetDesktopWindow(),DSSCL_NORMAL)),"cooperative level");
    lines[0]=silent(device,44100,2,4000);
    lines[1]=silent(device,22050,1,4000);
    lines[2]=silent(device,48000,2,320);
    for (unsigned i=0;i<2;++i) check(SUCCEEDED(IDirectSoundBuffer_Play(lines[i],0,0,DSBPLAY_LOOPING)),"play loop");
    ready=CreateEventW(NULL,FALSE,FALSE,NULL);
    check(ready!=NULL,"sample gate");
    HANDLE thread=CreateThread(NULL,0,sample_positions,NULL,0,NULL);
    check(thread && WaitForSingleObject(ready,4000)==WAIT_OBJECT_0,"sampler");
    Sleep(750);
    const unsigned order[PHASES]={0,3,1,2,2,1,3,0};
    for (unsigned i=0;i<PHASES;++i) {
        struct phase *p=&phases[i];
        p->mask=order[i];
        p->begin=now();
        advance(p->begin+3000000);
        p->trigger=now();
        if (p->mask&1) {
            check(SUCCEEDED(IDirectSoundBuffer_SetCurrentPosition(lines[2],0)),"cue");
            check(SUCCEEDED(IDirectSoundBuffer_Play(lines[2],0,0,0)),"play effect");
            DWORD playing=0;
            check(SUCCEEDED(IDirectSoundBuffer_GetStatus(lines[2],&playing)) && (playing&DSBSTATUS_PLAYING),"effect started");
        }
        p->playing=now();
        for (unsigned frame=0;frame<36;++frame) {
            if (p->mask&2) {
                check(PatBlt(dc[0],0,0,WIDTH,HEIGHT,WHITENESS) &&
                      BitBlt(dc[1],0,0,WIDTH,HEIGHT,dc[0],0,0,SRCCOPY) && GdiFlush(),"offscreen draw");
                ++p->frames;
            }
            advance(p->playing+(int64_t)(frame+1)*10000000/60);
        }
        p->finished=now();
        advance(p->finished+5000000);
        for (unsigned j=0;j<3;++j) {
            DWORD state=0;
            check(SUCCEEDED(IDirectSoundBuffer_GetStatus(lines[j],&state)) &&
                  !!(state&DSBSTATUS_PLAYING)==(j<2),"playback state");
        }
        p->end=now();
    }
    Sleep(100);
    InterlockedExchange(&stop,1);
    DWORD code=1;
    check(WaitForSingleObject(thread,4000)==WAIT_OBJECT_0 && GetExitCodeThread(thread,&code) && !code,"join");
    check(CloseHandle(thread) && CloseHandle(ready),"thread close");
    for (unsigned i=0;i<3;++i) {
        check(SUCCEEDED(IDirectSoundBuffer_Stop(lines[i])),"stop");
        IDirectSoundBuffer_Release(lines[i]);
    }
    IDirectSound_Release(device);
    for (unsigned i=0;i<2;++i) {
        check(SelectObject(dc[i],original[i])==bmp[i] && DeleteObject(bmp[i]) && DeleteDC(dc[i]),"surface close");
    }
    check(printf("{\"type\":\"transition\",\"bits\":%u,\"nonce\":\"%s\",\"hz\":10000000,\"count\":%u}\n",
                 (unsigned)(8*sizeof(void *)),nonce,count)>0,"header");
    for (unsigned i=0;i<PHASES;++i) {
        struct phase *p=&phases[i];
        check(printf("{\"mask\":%u,\"frames\":%u,\"times\":[%" PRId64 ",%" PRId64 ",%" PRId64
                     ",%" PRId64 ",%" PRId64 "]}\n",p->mask,p->frames,p->begin,p->trigger,p->playing,p->finished,p->end)>0,"stage");
    }
    for (unsigned i=0;i<count;++i) {
        struct sample *p=&points[i];
        check(printf("[%" PRId64 ",%" PRId64 ",%" PRId64 ",%lu,%lu,%lu,%lu]\n",
              p->start,p->middle,p->end,p->play[0],p->play[1],p->write[0],p->write[1])>0,"sample");
    }
    check(puts("{\"type\":\"complete\",\"loops\":2,\"effects\":4,\"frames\":144,\"joined\":true}")>=0 &&
          !fflush(stdout) && !ferror(stdout),"end");
    return 0;
}
