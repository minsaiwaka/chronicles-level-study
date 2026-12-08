// The public desktop entry point uses the same simulation and renderer as the UDK adapter.
#define NOMINMAX
#define UNICODE
#include <windows.h>
#include <objbase.h>
#pragma comment(lib,"ole32.lib")
#include <algorithm>
#include <chrono>
#include <initializer_list>
#include <string_view>

extern "C" {
    __declspec(dllimport) int __stdcall MoInit();
    __declspec(dllimport) int __stdcall MoFrame(float, int, int, int);
    __declspec(dllimport) int __stdcall MoPresent(int, int);
    __declspec(dllimport) int __stdcall MoShutdown();
    __declspec(dllimport) int __stdcall MoTest(int);
}

constexpr wchar_t title[] = L"Chronicles Level Design Study";

LRESULT CALLBACK handleWindow(HWND window, UINT message, WPARAM key, LPARAM data) {
    if (message == WM_DESTROY) {
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(window, message, key, data);
}

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE, PWSTR arguments, int show) {
    const bool verify = std::wstring_view(arguments) == L"--verify";
    SetProcessDPIAware();
    WNDCLASSW type{};
    type.lpfnWndProc = handleWindow;
    type.hInstance = instance;
    type.hCursor = LoadCursorW(nullptr, IDC_ARROW);
    type.lpszClassName = L"ChroniclesLevelStudy";
    if (!RegisterClassW(&type)) return 1;
    RECT bounds{0, 0, std::min(1440, GetSystemMetrics(SM_CXSCREEN)-96),
                      std::min(810, GetSystemMetrics(SM_CYSCREEN)-96)};
    AdjustWindowRect(&bounds, WS_OVERLAPPEDWINDOW, FALSE);
    HWND window = CreateWindowW(type.lpszClassName, title, WS_OVERLAPPEDWINDOW,
        CW_USEDEFAULT, CW_USEDEFAULT, bounds.right-bounds.left, bounds.bottom-bounds.top,
        nullptr, nullptr, instance, nullptr);
    if (!window) return 1;
    const HRESULT com = CoInitializeEx(nullptr, COINIT_MULTITHREADED);
    if (!MoInit()) {
        if (!verify) MessageBoxW(window, L"资源或图形初始化失败，请重新运行 build.py 并检查 build/bin/Art。", title, MB_ICONERROR);
        if (SUCCEEDED(com)) CoUninitialize();
        return 2;
    }
    ShowWindow(window, show);
    using Clock=std::chrono::steady_clock;
    auto last=Clock::now();
    int status=0;
    bool running=true;
    while (running) {
        MSG msg{};
        while (PeekMessageW(&msg,nullptr,0,0,PM_REMOVE)) {
            if (msg.message==WM_QUIT) {running=false;break;}
            TranslateMessage(&msg);
            DispatchMessageW(&msg);
        }
        if (!running) break;
        if (IsIconic(window)) {WaitMessage();last=Clock::now();continue;}
        RECT rect{};GetClientRect(window,&rect);
        auto now=Clock::now();
        float dt=std::min(std::chrono::duration<float>(now-last).count(),.06f);
        last=now;
        // The interface layout uses a fixed logical canvas. Presentation handles window scaling.
        MoFrame(dt,0,1920,1080);
        if (!MoPresent(rect.right,rect.bottom)) {status=3;break;}
        if (verify) {
            // Alarm recovery, devices, timed gate, depth crossing and the complete route.
            for (int test : {5,10,16,18,0}) {
                if (!MoTest(test)) {status=10+test;break;}
            }
            break;
        }
    }
    MoShutdown();
    if (SUCCEEDED(com)) CoUninitialize();
    if(IsWindow(window))DestroyWindow(window);
    return status;
}
