#include "frames.hpp"
#include <shobjidl.h>
#include <shellapi.h>
#include <winrt/Windows.System.h>
#include <DispatcherQueue.h>
#include <cstdio>
#include <cwchar>
#include <stdexcept>

namespace capture {
namespace {
struct Apartment {
    Apartment() { winrt::init_apartment(winrt::apartment_type::single_threaded); }
    ~Apartment() { winrt::uninit_apartment(); }
};
struct PickerOwner {
    HWND hwnd{};
    bool topologyChanged = false;

    static LRESULT CALLBACK procedure(HWND window, UINT msg, WPARAM w, LPARAM l) noexcept {
        if (msg == WM_NCCREATE) {
            auto create = reinterpret_cast<CREATESTRUCTW*>(l);
            SetWindowLongPtrW(window, GWLP_USERDATA, reinterpret_cast<LONG_PTR>(create->lpCreateParams));
        }
        auto self = reinterpret_cast<PickerOwner*>(GetWindowLongPtrW(window, GWLP_USERDATA));
        if (self && msg == WM_DISPLAYCHANGE) self->topologyChanged = true;
        return DefWindowProcW(window, msg, w, l);
    }
    PickerOwner() {
        WNDCLASSW cls{};
        cls.hInstance = GetModuleHandleW(nullptr);
        cls.lpfnWndProc = procedure;
        cls.lpszClassName = L"WindowsAgentPickerOwner";
        cls.hbrBackground = GetSysColorBrush(COLOR_BTNFACE);
        if (!RegisterClassW(&cls)) winrt::throw_last_error();
        hwnd = CreateWindowExW(WS_EX_TOOLWINDOW, cls.lpszClassName, L"Windows Agent - Local preview",
            WS_OVERLAPPED | WS_CAPTION, CW_USEDEFAULT, CW_USEDEFAULT,
            MulDiv(340, GetDpiForSystem(), 96), MulDiv(94, GetDpiForSystem(), 96),
            nullptr, nullptr, cls.hInstance, this);
        if (!hwnd) winrt::throw_last_error();
    }
    void showForSelection() {
        // A hidden owner can make Windows dismiss the picker immediately.
        // Keep the preview independent so its Stop button remains available.
        RECT rect{};
        check(GetClientRect(hwnd, &rect));
        auto hint = CreateWindowExW(0, L"STATIC", L"Use Stop in the preview to cancel.",
            WS_CHILD | WS_VISIBLE | SS_CENTER | SS_CENTERIMAGE, 0, 0, rect.right, rect.bottom,
            hwnd, nullptr, GetModuleHandleW(nullptr), nullptr);
        if (!hint) winrt::throw_last_error();
        SendMessageW(hint, WM_SETFONT, reinterpret_cast<WPARAM>(GetStockObject(DEFAULT_GUI_FONT)), FALSE);
        ShowWindow(hwnd, SW_SHOWNORMAL);
        UpdateWindow(hwnd);
    }
    ~PickerOwner() { if (hwnd) DestroyWindow(hwnd); }
};

uintptr_t number(wchar_t const* arg) {
    wchar_t* end{};
    auto n = std::wcstoull(arg, &end, 10);
    if (!n || *end || n == UINT64_MAX) winrt::throw_hresult(E_INVALIDARG);
    return static_cast<uintptr_t>(n);
}

std::string execute(Channel& channel, SharedView& view, Status& status,
                    HANDLE stop, HANDLE parent, DWORD previewPid, HANDLE notify,
                    std::array<HANDLE, slots> locks, char const*& stage) {
    // Stop may have raced process creation. Do not create a picker in that case.
    auto initialStop = WaitForSingleObject(stop, 0);
    if (initialStop == WAIT_FAILED) winrt::throw_last_error();
    if (initialStop == WAIT_OBJECT_0) return "Stopped before selection";
    stage = "Initialize WinRT";
    Apartment apartment;
    winrt::Windows::System::DispatcherQueueController dispatcher{nullptr};
    DispatcherQueueOptions options{sizeof(DispatcherQueueOptions), DQTYPE_THREAD_CURRENT, DQTAT_COM_STA};
    winrt::check_hresult(CreateDispatcherQueueController(options,
        reinterpret_cast<ABI::Windows::System::IDispatcherQueueController**>(winrt::put_abi(dispatcher))));
    stage = "Check Windows Graphics Capture support";
    if (!wc::GraphicsCaptureSession::IsSupported())
        throw winrt::hresult_error(E_NOTIMPL, L"Windows Graphics Capture is unavailable on this desktop.");
    stage = "Open capture picker";
    PickerOwner owner;
    wc::GraphicsCapturePicker picker;
    winrt::check_hresult(picker.as<IInitializeWithWindow>()->Initialize(owner.hwnd));
    if (WaitForSingleObject(stop, 0) == WAIT_OBJECT_0) return "Stopped before selection";
    owner.showForSelection();
    // Activation can arrive after ShowWindow returns. Pump messages and keep
    // cancellation live instead of asking Windows to open a background picker.
    auto activationDeadline = GetTickCount64() + 2000;
    bool activationRequested = false;
    winrt::Windows::Foundation::IAsyncOperation<wc::GraphicsCaptureItem> selection{nullptr};
    CaptureHost host(view, status, locks, notify, stop, parent);
    HANDLE signals[]{stop, parent, host.closedEvent(), host.frameEvent()};
    bool running = false;
    std::string reason = "Stopped";
    auto nextBeat = GetTickCount64();
    for (;;) {
        stage = "Capture event wait";
        DWORD w = MsgWaitForMultipleObjectsEx(4, signals, 25, QS_ALLINPUT, MWMO_INPUTAVAILABLE);
        if (w == WAIT_FAILED) winrt::throw_last_error();
        if (w == WAIT_OBJECT_0 || w == WAIT_OBJECT_0 + 1) {
            if (!running && selection) selection.Cancel();
            break;
        }
        if (w == WAIT_OBJECT_0 + 2) {
            reason = "Source closed";
            break;
        }
        if (w == WAIT_OBJECT_0 + 3 && running) {
            stage = "Acquire, resize or publish WGC frame";
            host.receive();
        }
        MSG message{};
        for (int count = 0; count < 32 && PeekMessageW(&message, nullptr, 0, 0, PM_REMOVE); ++count) {
            if (message.message == WM_QUIT) return "Picker closed";
            TranslateMessage(&message);
            DispatchMessageW(&message);
        }
        if (owner.topologyChanged) {
            if (!running && selection) selection.Cancel();
            reason = "Display configuration changed. Select the source again.";
            break;
        }
        if (!running && !selection) {
            stage = "Activate Windows source picker";
            auto foreground = GetForegroundWindow();
            if (foreground == owner.hwnd && IsWindowVisible(owner.hwnd)) {
                if (WaitForSingleObject(stop, 0) == WAIT_OBJECT_0) return "Stopped before selection";
                selection = picker.PickSingleItemAsync();
            } else if (GetTickCount64() >= activationDeadline) {
                throw winrt::hresult_error(HRESULT_FROM_WIN32(ERROR_TIMEOUT),
                    L"Windows did not activate the picker owner. Return to the preview and choose a source again.");
            } else if (foreground && !activationRequested) {
                // Only ask once, when our own preview is foreground. Respect a denial.
                DWORD foregroundPid{};
                GetWindowThreadProcessId(foreground, &foregroundPid);
                if (foregroundPid == previewPid) {
                    activationRequested = true;
                    SetForegroundWindow(owner.hwnd);
                }
            }
        }
        if (!running && selection && selection.Status() != winrt::Windows::Foundation::AsyncStatus::Started) {
            stage = "Resolve capture picker";
            // Retain the HWND for display-change notifications, outside the preview.
            ShowWindow(owner.hwnd, SW_HIDE);
            if (selection.Status() == winrt::Windows::Foundation::AsyncStatus::Canceled)
                return "Selection cancelled";
            auto item = selection.GetResults();
            if (!item) return "Selection cancelled";
            if (WaitForSingleObject(stop, 0) == WAIT_OBJECT_0) return "Stopped before capture";
            stage = "Initialize D3D11 and start WGC";
            // Only the selected item can start capture. If it was revoked
            // during setup, the next wait reports the latched exit reason.
            running = host.start(item);
            if (!running) continue;
            nextBeat = 0;
        }
        auto now = GetTickCount64();
        if (now >= nextBeat) {
            stage = "Check D3D11 device";
            if (running) host.checkDevice();
            stage = "Send capture status";
            channel.send(status);
            nextBeat = now + 250;
        }
    }
    stage = "Release WGC resources";
    host.stop();
    return reason;
}
} // namespace

int run(int argc, wchar_t** argv) {
    // Only the launcher's inherited anonymous objects carry authority to access media.
    if (argc != 9) return ERROR_BAD_ARGUMENTS;
    std::wstring suffix = argv[1];
    if (suffix.size() != 32 || suffix.find_first_not_of(L"0123456789abcdef") != std::wstring::npos)
        return ERROR_BAD_ARGUMENTS;
    DWORD pid = static_cast<DWORD>(number(argv[2]));
    winrt::handle parent{OpenProcess(SYNCHRONIZE, FALSE, pid)};
    if (!parent) winrt::throw_last_error();
    std::array<winrt::handle, 6> inherited;
    for (size_t i = 0; i < inherited.size(); ++i)
        inherited[i].attach(reinterpret_cast<HANDLE>(number(argv[i + 3])));
    Channel channel(L"\\\\.\\pipe\\WindowsAgent-" + suffix, pid);
    Status status;
    SharedView view(inherited[0].get());
    view.validate(status);
    channel.send(status);
    char const* stage = "Capture startup";
    try {
        std::array<HANDLE, slots> locks{
            inherited[3].get(), inherited[4].get(), inherited[5].get()};
        auto end = execute(channel, view, status, inherited[1].get(), parent.get(), pid,
                           inherited[2].get(), locks, stage);
        channel.finish(status, Phase::ended, end);
        return 0;
    } catch (winrt::hresult_error const& e) {
        char code[32]{};
        std::snprintf(code, sizeof(code), " HRESULT 0x%08X ", static_cast<unsigned>(e.code().value));
        channel.finish(status, Phase::fault, std::string(stage) + code + winrt::to_string(e.message()));
        return 1;
    } catch (std::exception const& e) {
        channel.finish(status, Phase::fault, std::string(stage) + " " + e.what());
        return 1;
    }
}
}

int WINAPI wWinMain(HINSTANCE, HINSTANCE, PWSTR, int) {
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    SetErrorMode(SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX | SEM_NOOPENFILEERRORBOX);
    int count{};
    auto args = CommandLineToArgvW(GetCommandLineW(), &count);
    if (!args) return static_cast<int>(GetLastError());
    int result{};
    try {
        result = capture::run(count, args);
    } catch (winrt::hresult_error const& e) {
        result = e.code().value;
    } catch (...) {
        result = ERROR_UNHANDLED_EXCEPTION;
    }
    LocalFree(args);
    return result;
}
