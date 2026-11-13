#define COBJMACROS
#include <windows.h>
#include <d3d11.h>
#include <dxgi1_2.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

static const WCHAR class_name[] = L"CiderRootDispatcherFixture";

static DWORD parse_id(const char *value, int base)
{
    char *end;
    unsigned long number;
    errno = 0;
    number = strtoul(value, &end, base);
    return errno || end == value || *end || number > UINT32_MAX ? 0 : (DWORD)number;
}

static HWND window_handle(DWORD id)
{
    return (HWND)(LONG_PTR)(LONG)id;
}

static HWND make_window(HINSTANCE instance, HWND parent)
{
    return CreateWindowExW(0, class_name, L"Cider root dispatcher fixture",
                           (parent ? WS_CHILD : WS_OVERLAPPEDWINDOW) | WS_VISIBLE,
                           20, 20, 160, 120, parent, NULL, instance, NULL);
}

static unsigned int canary_count;

static LRESULT CALLBACK window_proc(HWND window, UINT message, WPARAM wp, LPARAM lp)
{
    if (message == WM_APP + 1) { ++canary_count; return 0; }
    return DefWindowProcW(window, message, wp, lp);
}

static int environment_enabled(const WCHAR *key)
{
    WCHAR value[4];
    return GetEnvironmentVariableW(key, value, 4) == 1 && value[0] == L'1';
}

static int draw_and_present(ID3D11Device *device, ID3D11Texture2D *buffer, IDXGISwapChain1 *chain)
{
    const FLOAT red[4] = {1, 0, 0, 1};
    ID3D11DeviceContext *context = NULL;
    ID3D11RenderTargetView *target = NULL;
    ID3D11Texture2D *staging = NULL;
    D3D11_TEXTURE2D_DESC desc;
    D3D11_MAPPED_SUBRESOURCE mapped;
    ULONGLONG deadline = GetTickCount64() + 5000;
    unsigned int x, y, count = 0;
    HRESULT hr;
    int result = 0;

    ID3D11Device_GetImmediateContext(device, &context);
    if (!context || FAILED(ID3D11Device_CreateRenderTargetView(device, (ID3D11Resource *)buffer, NULL, &target))) goto done;
    ID3D11Texture2D_GetDesc(buffer, &desc);
    if (desc.Width != 64 || desc.Height != 64 || desc.Format != DXGI_FORMAT_B8G8R8A8_UNORM) goto done;
    desc.Usage = D3D11_USAGE_STAGING;
    desc.BindFlags = desc.MiscFlags = 0;
    desc.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
    if (FAILED(ID3D11Device_CreateTexture2D(device, &desc, NULL, &staging))) goto done;
    ID3D11DeviceContext_ClearRenderTargetView(context, target, red);
    ID3D11DeviceContext_CopyResource(context, (ID3D11Resource *)staging, (ID3D11Resource *)buffer);
    ID3D11DeviceContext_Flush(context);
    do {
        hr = ID3D11DeviceContext_Map(context, (ID3D11Resource *)staging, 0, D3D11_MAP_READ,
                                    D3D11_MAP_FLAG_DO_NOT_WAIT, &mapped);
        if (hr != DXGI_ERROR_WAS_STILL_DRAWING) break;
        Sleep(1);
    } while (GetTickCount64() < deadline);
    if (FAILED(hr)) goto done;
    if (GetTickCount64() < deadline && mapped.pData && mapped.RowPitch >= 256)
        for (y = 0; y < 64; ++y) {
            const unsigned char *row = (const unsigned char *)mapped.pData + (size_t)y * mapped.RowPitch;
            for (x = 0; x < 64; ++x)
                if (!row[4*x] && !row[4*x+1] && row[4*x+2] == 255 && row[4*x+3] == 255) ++count;
        }
    ID3D11DeviceContext_Unmap(context, (ID3D11Resource *)staging, 0);
    printf("producer-red-pixels=%u\n", count);
    if (count != 4096) goto done;
    hr = IDXGISwapChain1_Present(chain, 0, 0);
    printf("foreign-present hr=%08lx\n", (unsigned long)(DWORD)hr);
    result = hr == S_OK;
done:
    if (staging) ID3D11Texture2D_Release(staging);
    if (target) ID3D11RenderTargetView_Release(target);
    if (context) ID3D11DeviceContext_Release(context);
    return result;
}

static int probe(HWND root, HWND foreign, DWORD owner, const char *event_name)
{
    static const DXGI_SWAP_CHAIN_DESC1 desc = {
        .Width = 64, .Height = 64, .Format = DXGI_FORMAT_B8G8R8A8_UNORM,
        .SampleDesc = {1, 0}, .BufferUsage = DXGI_USAGE_RENDER_TARGET_OUTPUT,
        .BufferCount = 1, .Scaling = DXGI_SCALING_STRETCH, .SwapEffect = DXGI_SWAP_EFFECT_DISCARD,
        .AlphaMode = DXGI_ALPHA_MODE_IGNORE,
    };
    ID3D11Device *device = NULL;
    IDXGIDevice *dxgi = NULL;
    IDXGIAdapter *adapter = NULL;
    IDXGIFactory2 *factory = NULL;
    IDXGISwapChain1 *chain = NULL;
    ID3D11Texture2D *buffer = NULL;
    DWORD root_pid = 0, foreign_pid = 0, root_tid;
    HANDLE ready;
    DWORD ready_result;
    HRESULT hr;
    int result = 10;

    if (!owner || owner == GetCurrentProcessId() || !root || !foreign || root == foreign ||
        !(root_tid = GetWindowThreadProcessId(root, &root_pid)) || GetWindowThreadProcessId(foreign, &foreign_pid) != root_tid ||
        root_pid != owner || foreign_pid != owner || GetParent(foreign) != root || GetAncestor(foreign, GA_ROOT) != root)
        return 11;
    if (!environment_enabled(L"DXMT_ALLOW_CROSS_PROCESS_SWAPCHAIN") ||
        !environment_enabled(L"WINEMAC_EXPERIMENTAL_REMOTE_RENDERER")) return 12;
    ready = OpenEventA(SYNCHRONIZE, FALSE, event_name);
    if (!ready) return 13;
    ready_result = WaitForSingleObject(ready, 5000);
    CloseHandle(ready);
    if (ready_result != WAIT_OBJECT_0 || !PostMessageW(root, WM_APP + 1, 0, 0)) return 13;
    printf("peer-ready owner=%lu root=%08lx child=%08lx\n", (unsigned long)owner,
           (unsigned long)(DWORD)(uintptr_t)root, (unsigned long)(DWORD)(uintptr_t)foreign);
    hr = D3D11CreateDevice(NULL, D3D_DRIVER_TYPE_HARDWARE, NULL, D3D11_CREATE_DEVICE_BGRA_SUPPORT,
                          NULL, 0, D3D11_SDK_VERSION, &device, NULL, NULL);
    if (FAILED(hr) || !device || FAILED(ID3D11Device_QueryInterface(device, &IID_IDXGIDevice, (void **)&dxgi)) ||
        FAILED(IDXGIDevice_GetAdapter(dxgi, &adapter)) ||
        FAILED(IDXGIAdapter_GetParent(adapter, &IID_IDXGIFactory2, (void **)&factory))) goto done;
    result = 14;
    if (!GetWindowThreadProcessId(foreign, &foreign_pid) || foreign_pid != owner || GetParent(foreign) != root)
        goto done;
    hr = IDXGIFactory2_CreateSwapChainForHwnd(factory, (IUnknown *)device, foreign, &desc, NULL, NULL, &chain);
    printf("foreign-swapchain hr=%08lx null=%d\n", (unsigned long)(DWORD)hr, chain == NULL);
    if (hr != S_OK || !chain) goto done;
    result = 15;
    hr = IDXGISwapChain1_GetBuffer(chain, 0, &IID_ID3D11Texture2D, (void **)&buffer);
    printf("foreign-backbuffer hr=%08lx null=%d\n", (unsigned long)(DWORD)hr, buffer == NULL);
    if (hr != S_OK || !buffer) goto done;
    result = draw_and_present(device, buffer, chain) ? 0 : 16;
done:
    if (buffer) ID3D11Texture2D_Release(buffer);
    if (chain) IDXGISwapChain1_Release(chain);
    if (factory) IDXGIFactory2_Release(factory);
    if (adapter) IDXGIAdapter_Release(adapter);
    if (dxgi) IDXGIDevice_Release(dxgi);
    if (device) ID3D11Device_Release(device);
    return result;
}

static DWORD wait_peer(HANDLE process, DWORD pid)
{
    DWORD exit_code;
    if (WaitForSingleObject(process, 25000) == WAIT_OBJECT_0)
    {
        if (!GetExitCodeProcess(process, &exit_code)) return 22;
        printf("peer pid=%lu exit=%08lx\n", (unsigned long)pid, (unsigned long)exit_code);
        return exit_code;
    }
    if (TerminateProcess(process, 23)) WaitForSingleObject(process, 2000);
    return 23;
}

static int host(HINSTANCE instance)
{
    STARTUPINFOW startup = { .cb = sizeof(startup) };
    PROCESS_INFORMATION process;
    WCHAR exe[1024], command[1200], event_name[80];
    HANDLE ready = NULL;
    MSG canary;
    HWND root = NULL, child = NULL;
    DWORD length, result = 20;
    int written;
    root = make_window(instance, NULL);
    if (!root || !(child = make_window(instance, root))) goto done;
    ShowWindow(root, SW_SHOWNORMAL);
    UpdateWindow(root);
    if (!IsWindowVisible(root) || !IsWindowVisible(child) || IsIconic(root)) goto done;
    length = GetModuleFileNameW(instance, exe, 1024);
    if (!length || length >= 1024) goto done;
    written = swprintf(event_name, 80, L"Local\\CiderRootDispatcher-%08lx-%016llx",
                       (unsigned long)GetCurrentProcessId(), (unsigned long long)GetTickCount64());
    if (written < 0 || written >= 80) goto done;
    SetLastError(0);
    ready = CreateEventW(NULL, TRUE, FALSE, event_name);
    if (!ready || GetLastError() == ERROR_ALREADY_EXISTS) goto done;
    written = swprintf(command, 1200, L"\"%ls\" --probe %08lx %08lx %lu %ls", exe,
                       (unsigned long)(DWORD)(uintptr_t)root, (unsigned long)(DWORD)(uintptr_t)child,
                       (unsigned long)GetCurrentProcessId(), event_name);
    if (written < 0 || written >= 1200 ||
        !CreateProcessW(exe, command, NULL, NULL, FALSE, 0, NULL, NULL, &startup, &process)) goto done;
    CloseHandle(process.hThread);
    printf("owner-ready pid=%lu root=%08lx child=%08lx\n", (unsigned long)GetCurrentProcessId(),
           (unsigned long)(DWORD)(uintptr_t)root, (unsigned long)(DWORD)(uintptr_t)child);
    fflush(stdout);
    if (!SetEvent(ready)) {
        if (TerminateProcess(process.hProcess, 24)) WaitForSingleObject(process.hProcess, 2000);
        result = 24;
    } else result = wait_peer(process.hProcess, process.dwProcessId);
    if (!result) {
        unsigned int before = canary_count;
        BOOL queued = PeekMessageW(&canary, root, WM_APP + 1, WM_APP + 1, PM_REMOVE);
        if (queued) DispatchMessageW(&canary);
        printf("owner-canary before=%u pending=%d after=%u\n", before, !!queued, canary_count);
        if (before || !queued || canary_count != 1) result = 25;
    }
    CloseHandle(process.hProcess);
done:
    if (ready) CloseHandle(ready);
    if (child && !DestroyWindow(child)) result = 21;
    if (root && !DestroyWindow(root)) result = 21;
    return result ? 1 : 0;
}

int main(int argc, char **argv)
{
    HINSTANCE instance = GetModuleHandleW(NULL);
    WNDCLASSW wc = {.lpfnWndProc = window_proc, .hInstance = instance, .lpszClassName = class_name};
    int result;
    if (!instance || !RegisterClassW(&wc)) return 2;
    if (argc == 1) result = host(instance);
    else if (argc == 6 && !strcmp(argv[1], "--probe"))
        result = probe(window_handle(parse_id(argv[2], 16)), window_handle(parse_id(argv[3], 16)), parse_id(argv[4], 10), argv[5]);
    else result = 3;
    if (!UnregisterClassW(class_name, instance)) return 4;
    return result;
}
