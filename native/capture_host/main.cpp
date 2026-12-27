#include "frames.hpp"
#include <shobjidl.h>
#include <shellapi.h>
#include <winrt/Windows.System.h>
#include <DispatcherQueue.h>
#include <cstdio>
#include <cwchar>
#include <stdexcept>
#include <string_view>

namespace capture {
namespace {
struct Apartment {
    Apartment() { winrt::init_apartment(winrt::apartment_type::single_threaded); }
    ~Apartment() { winrt::uninit_apartment(); }
};

// Bound to the helper's STA. Keep a live video preview visible through
// idle timeouts without changing the power plan or blocking explicit sleep.
struct PreviewPower {
    EXECUTION_STATE previous{};

    void acquire() {
        previous = SetThreadExecutionState(ES_CONTINUOUS | ES_DISPLAY_REQUIRED | ES_SYSTEM_REQUIRED);
        if (!previous)
            throw winrt::hresult_error(E_FAIL, L"Windows rejected the active preview display request.");
    }
    void release() {
        if (previous && !SetThreadExecutionState(previous | ES_CONTINUOUS))
            throw winrt::hresult_error(E_FAIL, L"Windows could not release the preview display request.");
        previous = 0;
    }
    ~PreviewPower() {
        if (previous) SetThreadExecutionState(previous | ES_CONTINUOUS);
    }
};

struct PickerOwner {
    HWND hwnd{};
    HWND hint{};
    HWND dialog{};
    std::wstring caption;
    bool topologyChanged = false;
    bool closing = false;
    bool activationRequested = false;
    bool attentionRequested = false;

    static LRESULT CALLBACK procedure(HWND window, UINT msg, WPARAM w, LPARAM l) noexcept {
        if (msg == WM_NCCREATE) {
            auto create = reinterpret_cast<CREATESTRUCTW*>(l);
            SetWindowLongPtrW(window, GWLP_USERDATA, reinterpret_cast<LONG_PTR>(create->lpCreateParams));
        }
        auto self = reinterpret_cast<PickerOwner*>(GetWindowLongPtrW(window, GWLP_USERDATA));
        if (self && msg == WM_DISPLAYCHANGE) self->topologyChanged = true;
        if (self && msg == WM_CLOSE) {
            self->closing = true;
            return 0; // Keep the owner alive until the picker has finished.
        }
        return DefWindowProcW(window, msg, w, l);
    }
    PickerOwner() {
        WNDCLASSW cls{};
        cls.hInstance = GetModuleHandleW(nullptr);
        cls.lpfnWndProc = procedure;
        cls.lpszClassName = L"WindowsAgentPickerOwner";
        cls.hbrBackground = GetSysColorBrush(COLOR_BTNFACE);
        if (!RegisterClassW(&cls)) winrt::throw_last_error();
        // Explorer can host the picker in an independent window with no
        // GW_OWNER link. Give this selection a fresh public display label.
        // Do not use the private handshake cookie, a source name or a PID.
        GUID id{};
        winrt::check_hresult(CoCreateGuid(&id));
        wchar_t label[39]{};
        if (!StringFromGUID2(id, label, 39)) winrt::throw_hresult(E_UNEXPECTED);
        caption = L"Windows Agent - Local preview " + std::wstring(label);
        // A normal taskbar entry makes the owner accessible by keyboard
        // even when Windows denies the initial foreground transfer.
        hwnd = CreateWindowExW(WS_EX_APPWINDOW, cls.lpszClassName, L"Open picker - Windows Agent",
            WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU, CW_USEDEFAULT, CW_USEDEFAULT,
            MulDiv(420, GetDpiForSystem(), 96), MulDiv(104, GetDpiForSystem(), 96),
            nullptr, nullptr, cls.hInstance, this);
        if (!hwnd) winrt::throw_last_error();
    }
    bool matches(HWND candidate) const noexcept {
        if (!candidate || candidate == hwnd || !IsWindowVisible(candidate)) return false;
        DWORD pid{};
        GetWindowThreadProcessId(candidate, &pid);
        if (!pid || pid == GetCurrentProcessId()) return false;
        // GW_ENABLEDPOPUP can refer to a different window. Only inspect
        // captions in the Windows shell, never use an ownership guess.
        winrt::handle process{OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, FALSE, pid)};
        wchar_t path[MAX_PATH]{}, expected[MAX_PATH]{};
        DWORD length = MAX_PATH;
        auto n = GetWindowsDirectoryW(expected, MAX_PATH);
        if (!process || !n || n >= MAX_PATH || wcscat_s(expected, L"\\explorer.exe") != 0 ||
            !QueryFullProcessImageNameW(process.get(), 0, path, &length) || _wcsicmp(path, expected))
            return false;
        // The localized prompt includes the initiating caption and GUID.
        wchar_t title[512]{};
        int count = GetWindowTextW(candidate, title, 512);
        return count > 0 && std::wstring_view(title, count).find(caption) != std::wstring_view::npos;
    }
    void dismissDialog() {
        dialog = nullptr;
        EnumWindows([](HWND candidate, LPARAM param) noexcept -> BOOL {
            auto& self = *reinterpret_cast<PickerOwner*>(param);
            if (!self.matches(candidate)) return TRUE;
            self.dialog = candidate;
            return FALSE;
        }, reinterpret_cast<LPARAM>(this));
        if (matches(dialog)) check(PostMessageW(dialog, WM_SYSCOMMAND, SC_CLOSE, 0));
    }
    static bool previewIsForeground(DWORD previewPid) noexcept {
        DWORD foregroundPid{};
        HWND foreground = GetForegroundWindow();
        return foreground && GetWindowThreadProcessId(foreground, &foregroundPid)
            && foregroundPid == previewPid;
    }
    void showForSelection(DWORD previewPid) {
        // A hidden owner can make Windows dismiss the picker immediately.
        // Keep the preview independent so its Stop button remains available.
        RECT rect{};
        check(GetClientRect(hwnd, &rect));
        hint = CreateWindowExW(0, L"STATIC", L"Activate this window to open the Windows picker.",
            WS_CHILD | WS_VISIBLE | SS_CENTER | SS_CENTERIMAGE, 0, 0, rect.right, rect.bottom,
            hwnd, nullptr, GetModuleHandleW(nullptr), nullptr);
        if (!hint) winrt::throw_last_error();
        SendMessageW(hint, WM_SETFONT, reinterpret_cast<WPARAM>(GetStockObject(DEFAULT_GUI_FONT)), FALSE);
        ShowWindow(hwnd, previewIsForeground(previewPid) ? SW_SHOWNORMAL : SW_SHOWNOACTIVATE);
        UpdateWindow(hwnd);
    }
    bool readyForSelection(DWORD previewPid) {
        if (GetForegroundWindow() == hwnd && IsWindowVisible(hwnd) && !IsIconic(hwnd)) {
            check(SetWindowTextW(hwnd, caption.c_str()));
            check(SetWindowTextW(hint, L"Use Stop in the preview to cancel."));
            return true;
        }
        // Request focus only from our preview. A denial leaves a usable
        // taskbar entry instead of a failed or automatically retried session.
        if (!activationRequested && previewIsForeground(previewPid)) {
            activationRequested = true;
            if (SetForegroundWindow(hwnd)) return false;
        }
        if (!attentionRequested) {
            attentionRequested = true;
            FLASHWINFO info{sizeof(FLASHWINFO), hwnd, FLASHW_TRAY, 3, 0};
            FlashWindowEx(&info);
        }
        return false;
    }
    ~PickerOwner() { if (hwnd) DestroyWindow(hwnd); }
};

using Selection = winrt::Windows::Foundation::IAsyncOperation<wc::GraphicsCaptureItem>;
using AsyncStatus = winrt::Windows::Foundation::AsyncStatus;

bool pumpMessages() {
    MSG message{};
    for (int count = 0; count < 32 && PeekMessageW(&message, nullptr, 0, 0, PM_REMOVE); ++count) {
        if (message.message == WM_QUIT) return false;
        TranslateMessage(&message);
        DispatchMessageW(&message);
    }
    return true;
}

void cancelSelection(Selection const& selection, PickerOwner& owner) {
    if (!selection) return;
    // Explorer may acknowledge Cancel before showing or closing its window.
    // Keep pumping this STA within the launcher's one-second shutdown limit.
    auto start = GetTickCount64();
    auto deadline = start + 600;
    owner.dismissDialog();
    auto nextSearch = start + 50;
    if (selection.Status() == AsyncStatus::Started) selection.Cancel();
    for (;;) {
        auto now = GetTickCount64();
        if (!owner.dialog && now >= nextSearch) {
            owner.dismissDialog();
            nextSearch = now + 50;
        }
        if (selection.Status() != AsyncStatus::Started &&
            (owner.dialog ? !owner.matches(owner.dialog) : now >= start + 300)) break;
        if (now >= deadline)
            throw winrt::hresult_error(HRESULT_FROM_WIN32(ERROR_TIMEOUT),
                L"Windows did not confirm picker cancellation.");
        if (MsgWaitForMultipleObjectsEx(0, nullptr, 10, QS_ALLINPUT, MWMO_INPUTAVAILABLE)
                == WAIT_FAILED) winrt::throw_last_error();
        pumpMessages();
    }
    selection.Close();
}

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
    owner.showForSelection(previewPid);
    // The preview's existing selection watchdog bounds the human wait.
    // Continue sending status and watching Stop while focus is pending.
    Selection selection{nullptr};
    CaptureHost host(view, status, locks, notify, stop, parent);
    PreviewPower power;
    HANDLE signals[]{stop, parent, host.closedEvent(), host.frameEvent()};
    bool running = false;
    std::string reason = "Stopped";
    // The five-second launch watchdog covers WinRT and picker initialization.
    // Announce PICKING only once the owner can pump messages and send the next
    // beat. The reader's one-second heartbeat deadline starts at this packet.
    ULONGLONG nextBeat = 0;
    for (;;) {
        stage = "Capture event wait";
        signals[3] = host.frameEvent();
        DWORD w = MsgWaitForMultipleObjectsEx(4, signals, 25, QS_ALLINPUT, MWMO_INPUTAVAILABLE);
        if (w == WAIT_FAILED) winrt::throw_last_error();
        if (w == WAIT_OBJECT_0 || w == WAIT_OBJECT_0 + 1) {
            stage = "Cancel Windows source picker";
            if (!running) cancelSelection(selection, owner);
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
        if (!pumpMessages() || owner.closing || owner.topologyChanged) {
            stage = "Cancel Windows source picker";
            if (!running) cancelSelection(selection, owner);
            reason = owner.topologyChanged ? "Display configuration changed. Select the source again."
                                           : "Picker closed";
            break;
        }
        if (!running && !selection) {
            stage = "Activate Windows source picker";
            if (owner.readyForSelection(previewPid)) {
                if (WaitForSingleObject(stop, 0) == WAIT_OBJECT_0) return "Stopped before selection";
                selection = picker.PickSingleItemAsync();
            }
        }
        if (!running && selection && selection.Status() != AsyncStatus::Started) {
            stage = "Resolve capture picker";
            // Retain the HWND for display-change notifications, outside the preview.
            ShowWindow(owner.hwnd, SW_HIDE);
            if (selection.Status() == AsyncStatus::Canceled) {
                selection.Close();
                return "Selection cancelled";
            }
            auto item = selection.GetResults();
            selection.Close();
            selection = nullptr;
            if (!item) return "Selection cancelled";
            if (WaitForSingleObject(stop, 0) == WAIT_OBJECT_0) return "Stopped before capture";
            // Report progress before device initialization, regardless of the
            // time since the previous periodic picker status.
            channel.send(status);
            stage = "Initialize D3D11 and start WGC";
            // Only the selected item can start capture. If it was revoked
            // during setup, the next wait reports the latched exit reason.
            running = host.start(item);
            if (!running) continue;
            stage = "Keep active preview display awake";
            power.acquire();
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
    stage = "Release preview display request";
    power.release();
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
