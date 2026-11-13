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

static const WCHAR class_name[] = L"CiderDxmtViewFailureFixture";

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
    return CreateWindowExW(0, class_name, L"Cider DXMT failure fixture",
                           (parent ? WS_CHILD : WS_OVERLAPPEDWINDOW) | WS_VISIBLE,
                           20, 20, 160, 120, parent, NULL, instance, NULL);
}

static int failure_case(IDXGIFactory2 *factory, ID3D11Device *device, HWND window,
                        const DXGI_SWAP_CHAIN_DESC1 *desc, HRESULT expected, const char *label)
{
    IDXGISwapChain1 *const sentinel = (IDXGISwapChain1 *)(uintptr_t)1;
    IDXGISwapChain1 *chain = sentinel;
    HRESULT hr = IDXGIFactory2_CreateSwapChainForHwnd(factory, (IUnknown *)device, window,
                                                     desc, NULL, NULL, &chain);
    printf("%s hr=%08lx null=%d\n", label, (unsigned long)(DWORD)hr, chain == NULL);
    if (SUCCEEDED(hr) && chain && chain != sentinel) IDXGISwapChain1_Release(chain);
    return hr == expected && chain == NULL;
}

static int probe(HINSTANCE instance, HWND root, HWND foreign, DWORD owner)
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
    DWORD root_pid = 0, foreign_pid = 0;
    HWND stale, local = NULL;
    WCHAR setting[4];
    HRESULT hr;
    int result = 10;

    if (!owner || owner == GetCurrentProcessId() || !root || !foreign || root == foreign ||
        !GetWindowThreadProcessId(root, &root_pid) || !GetWindowThreadProcessId(foreign, &foreign_pid) ||
        root_pid != owner || foreign_pid != owner || GetParent(foreign) != root || GetAncestor(foreign, GA_ROOT) != root)
        return 11;
    if (GetEnvironmentVariableW(L"DXMT_ALLOW_CROSS_PROCESS_SWAPCHAIN", setting, 4) != 1 || setting[0] != L'1') return 12;
    SetLastError(0);
    if (GetEnvironmentVariableW(L"WINEMAC_EXPERIMENTAL_REMOTE_RENDERER", setting, 4) ||
        GetLastError() != ERROR_ENVVAR_NOT_FOUND) return 13;
    local = make_window(instance, NULL);
    if (!local) goto done;
    stale = make_window(instance, local);
    if (!stale || !DestroyWindow(stale) || IsWindow(stale)) goto done;
    hr = D3D11CreateDevice(NULL, D3D_DRIVER_TYPE_HARDWARE, NULL, D3D11_CREATE_DEVICE_BGRA_SUPPORT,
                          NULL, 0, D3D11_SDK_VERSION, &device, NULL, NULL);
    if (FAILED(hr) || !device || FAILED(ID3D11Device_QueryInterface(device, &IID_IDXGIDevice, (void **)&dxgi)) ||
        FAILED(IDXGIDevice_GetAdapter(dxgi, &adapter)) ||
        FAILED(IDXGIAdapter_GetParent(adapter, &IID_IDXGIFactory2, (void **)&factory))) goto done;
    result = 14;
    if (!failure_case(factory, device, stale, &desc, DXGI_ERROR_INVALID_CALL, "invalid-hwnd")) goto done;
    result = 15;
    if (!GetWindowThreadProcessId(foreign, &foreign_pid) || foreign_pid != owner || GetParent(foreign) != root ||
        !failure_case(factory, device, foreign, &desc, E_FAIL, "foreign-child")) goto done;
    result = 16;
    hr = IDXGIFactory2_CreateSwapChainForHwnd(factory, (IUnknown *)device, local, &desc, NULL, NULL, &chain);
    printf("local-control hr=%08lx null=%d\n", (unsigned long)(DWORD)hr, chain == NULL);
    if (hr != S_OK || !chain || FAILED(IDXGISwapChain1_GetBuffer(chain, 0, &IID_ID3D11Texture2D, (void **)&buffer)) || !buffer)
        goto done;
    result = 0;
done:
    if (buffer) ID3D11Texture2D_Release(buffer);
    if (chain) IDXGISwapChain1_Release(chain);
    if (factory) IDXGIFactory2_Release(factory);
    if (adapter) IDXGIAdapter_Release(adapter);
    if (dxgi) IDXGIDevice_Release(dxgi);
    if (device) ID3D11Device_Release(device);
    if (local && !DestroyWindow(local)) result = 17;
    return result;
}

static DWORD wait_peer(HANDLE process)
{
    ULONGLONG deadline = GetTickCount64() + 25000;
    DWORD result, exit_code;
    MSG msg;
    while (GetTickCount64() < deadline)
    {
        result = MsgWaitForMultipleObjectsEx(1, &process, 50, QS_ALLINPUT, MWMO_INPUTAVAILABLE);
        if (result == WAIT_OBJECT_0) return GetExitCodeProcess(process, &exit_code) ? exit_code : 22;
        if (result == WAIT_FAILED) break;
        while (GetTickCount64() < deadline && PeekMessageW(&msg, NULL, 0, 0, PM_REMOVE)) DispatchMessageW(&msg);
    }
    if (TerminateProcess(process, 23)) WaitForSingleObject(process, 2000);
    return 23;
}

static int host(HINSTANCE instance)
{
    STARTUPINFOW startup = { .cb = sizeof(startup) };
    PROCESS_INFORMATION process;
    WCHAR exe[1024], command[1120];
    HWND root = NULL, child = NULL;
    DWORD length, result = 20;
    int written;
    root = make_window(instance, NULL);
    if (!root || !(child = make_window(instance, root))) goto done;
    length = GetModuleFileNameW(instance, exe, 1024);
    if (!length || length >= 1024) goto done;
    written = swprintf(command, 1120, L"\"%ls\" --probe %08lx %08lx %lu", exe,
                       (unsigned long)(DWORD)(uintptr_t)root, (unsigned long)(DWORD)(uintptr_t)child,
                       (unsigned long)GetCurrentProcessId());
    if (written < 0 || written >= 1120 ||
        !CreateProcessW(exe, command, NULL, NULL, FALSE, 0, NULL, NULL, &startup, &process)) goto done;
    CloseHandle(process.hThread);
    result = wait_peer(process.hProcess);
    CloseHandle(process.hProcess);
    printf("peer pid=%lu exit=%08lx\n", (unsigned long)process.dwProcessId, (unsigned long)result);
done:
    if (child && !DestroyWindow(child)) result = 21;
    if (root && !DestroyWindow(root)) result = 21;
    return result ? 1 : 0;
}

int main(int argc, char **argv)
{
    HINSTANCE instance = GetModuleHandleW(NULL);
    WNDCLASSW wc = {.lpfnWndProc = DefWindowProcW, .hInstance = instance, .lpszClassName = class_name};
    int result;
    if (!instance || !RegisterClassW(&wc)) return 2;
    if (argc == 1) result = host(instance);
    else if (argc == 5 && !strcmp(argv[1], "--probe"))
        result = probe(instance, window_handle(parse_id(argv[2], 16)), window_handle(parse_id(argv[3], 16)), parse_id(argv[4], 10));
    else result = 3;
    if (!UnregisterClassW(class_name, instance)) return 4;
    return result;
}
