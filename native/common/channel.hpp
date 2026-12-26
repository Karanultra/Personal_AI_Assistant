#pragma once
#include <windows.h>
#include <unknwn.h>
#include <inspectable.h>
#include <winrt/base.h>
#include <array>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <string>
#include <string_view>
#include <algorithm>

namespace capture {
constexpr uint32_t magic = 0x31434757; // WGC1
constexpr uint16_t version = 1;
constexpr size_t slots = 3;
constexpr size_t pixels = 4096u * 2304u;
constexpr size_t stride = 64 + pixels * 4;
constexpr size_t mapBytes = 64 + slots * stride;

struct Header {
    uint32_t signature;
    uint32_t protocol;
    std::array<uint8_t, 16> cookie;
    volatile LONG64 generation;
};
struct Frame {
    uint64_t number;
    uint64_t generation;
    int64_t source100ns;
    uint32_t width, height;
};
enum class Phase : uint16_t { picking = 1, active, ended, fault };
struct Status {
    uint32_t signature = magic;
    uint16_t protocol = version;
    Phase phase = Phase::picking;
    std::array<uint8_t, 16> cookie{};
    uint64_t generation{}, captured{}, dropped{}, published{}, maxGap100ns{};
    uint32_t width{}, height{};
    char detail[1024]{};
};
static_assert(sizeof(Header) == 32 && offsetof(Header, generation) == 24);
static_assert(sizeof(Frame) == 32 && sizeof(Status) == 1096);

inline void check(BOOL result) {
    if (!result) winrt::throw_last_error();
}
inline winrt::handle makeEvent(bool manual = false) {
    winrt::handle event{ CreateEventW(nullptr, manual, FALSE, nullptr) };
    if (!event) winrt::throw_last_error();
    return event;
}

// One outstanding status message. A stalled preview never holds up the producer.
class Channel {
    winrt::handle pipe_;
    winrt::handle written_{makeEvent(true)};
    OVERLAPPED io_{};
    Status pending_{};
    bool busy_ = false;
    bool drain(DWORD timeout) {
        if (!busy_) return true;
        auto wait = WaitForSingleObject(written_.get(), timeout);
        if (wait == WAIT_TIMEOUT) return false;
        if (wait != WAIT_OBJECT_0) winrt::throw_last_error();
        DWORD bytes{};
        check(GetOverlappedResult(pipe_.get(), &io_, &bytes, FALSE));
        busy_ = false;
        if (bytes != sizeof(Status)) winrt::throw_hresult(E_UNEXPECTED);
        return true;
    }
public:
    Channel(std::wstring const& name, DWORD parent) {
        // GENERIC_WRITE would also request permission to create pipe instances.
        constexpr DWORD access = FILE_WRITE_DATA | FILE_READ_ATTRIBUTES | SYNCHRONIZE;
        auto pipe = CreateFileW(name.c_str(), access, 0, nullptr, OPEN_EXISTING,
            FILE_FLAG_OVERLAPPED | SECURITY_SQOS_PRESENT | SECURITY_IDENTIFICATION, nullptr);
        if (pipe == INVALID_HANDLE_VALUE) winrt::throw_last_error();
        pipe_.attach(pipe);
        ULONG pid{};
        check(GetNamedPipeServerProcessId(pipe_.get(), &pid));
        if (pid != parent) winrt::throw_hresult(E_ACCESSDENIED);
    }
    Channel(Channel const&) = delete;
    Channel& operator=(Channel const&) = delete;
    ~Channel() {
        if (busy_) {
            CancelIoEx(pipe_.get(), &io_);
            DWORD bytes{};
            GetOverlappedResult(pipe_.get(), &io_, &bytes, TRUE);
        }
    }
    void send(Status const& status, bool final = false) {
        if (!drain(final ? 100 : 0)) return;
        pending_ = status;
        io_ = {};
        io_.hEvent = written_.get();
        check(ResetEvent(io_.hEvent));
        DWORD sent{};
        if (!WriteFile(pipe_.get(), &pending_, sizeof(Status), &sent, &io_)) {
            if (GetLastError() != ERROR_IO_PENDING) winrt::throw_last_error();
            busy_ = true;
        } else if (sent != sizeof(Status)) {
            winrt::throw_hresult(E_UNEXPECTED);
        }
        if (final) drain(100);
    }
    void finish(Status& status, Phase phase, std::string_view detail) {
        status.phase = phase;
        auto n = (std::min)(detail.size(), sizeof(status.detail)-1);
        std::memcpy(status.detail, detail.data(), n);
        status.detail[n] = 0;
        send(status, true);
    }
};

struct SharedView {
    uint8_t* base;
    explicit SharedView(HANDLE mapping) :
        base(static_cast<uint8_t*>(MapViewOfFile(mapping, FILE_MAP_WRITE, 0, 0, mapBytes))) {
        if (!base) winrt::throw_last_error();
    }
    ~SharedView() { UnmapViewOfFile(base); }
    SharedView(SharedView const&) = delete;
    Header& header() { return *reinterpret_cast<Header*>(base); }
    void validate(Status& status) {
        auto& h = header();
        if (h.signature != magic || h.protocol != version)
            winrt::throw_hresult(HRESULT_FROM_WIN32(ERROR_REVISION_MISMATCH));
        status.cookie = h.cookie;
    }
};
} // namespace capture
