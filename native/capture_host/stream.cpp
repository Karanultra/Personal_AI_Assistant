// Isolated #46 trial. Verify the entire public panel against the operator
// window's own opaque drawing. The DLL never returns a pointer or pixel.
#include <windows.h>
#include <cstdint>
#include <cstring>

namespace {
constexpr int x = 48, y = 96, width = 640, height = 360;

bool owned(HWND window, int w, int h) noexcept {
    DWORD pid{};
    RECT client{};
    return GetWindowThreadProcessId(window, &pid) && pid == GetCurrentProcessId()
        && IsWindowVisible(window) && !IsIconic(window)
        && GetForegroundWindow() == window && GetClientRect(window, &client)
        && client.right == w && client.bottom == h;
}
}

// 1 means exact match. 0 excludes other frames (including stale paints or
// the cursor). -1 invalidates the session on ownership, size or layout loss.
extern "C" __declspec(dllexport) int __cdecl match_panel(
    HWND window, int w, int h, const std::uint8_t* bgra, size_t bytes,
    const std::uint8_t* approved, size_t length) noexcept {
    if (!window || !bgra || !approved || w < x + width || h < y + height
            || w > 4096 || h > 2304 || bytes != size_t(w) * h * 4
            || length != size_t(width) * height * 4 || !owned(window, w, h))
        return -1;
    for (int row = 0; row < height; ++row) {
        const auto* captured = bgra + 4 * ((y + row) * w + x);
        const auto* expected = approved + 4 * row * width;
        if (std::memcmp(captured, expected, width * 4) != 0)
            return 0;
    }
    return owned(window, w, h) ? 1 : -1;
}
