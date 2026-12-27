#include "frames.hpp"

namespace capture {
namespace {
struct Lease {
    HANDLE mutex;
    ~Lease() { ReleaseMutex(mutex); }
};
struct Readback {
    ID3D11DeviceContext* context;
    ID3D11Texture2D* texture;
    ~Readback() { context->Unmap(texture, 0); }
};
}

void CaptureHost::invalidate() noexcept {
    // Readers recheck the shared generation after copying a slot. Revoke
    // their view before releasing resources, even if a later Close throws.
    if (InterlockedExchange64(&shared_.header().generation, 0) != 0)
        SetEvent(notify_);
}

bool CaptureHost::revoked() {
    HANDLE signals[]{stop_, parent_, wake_->closed.get()};
    auto result = WaitForMultipleObjects(3, signals, FALSE, 0);
    if (result == WAIT_FAILED) winrt::throw_last_error();
    if (result == WAIT_TIMEOUT) return false;
    invalidate();
    return true;
}

void CaptureHost::configure(Size size) {
    if (size.Width <= 0 || size.Height <= 0 || size.Width > 8192 || size.Height > 8192 ||
        uint64_t(size.Width) * size.Height > pixels) {
        throw winrt::hresult_invalid_argument(L"Selected source exceeds the bounded capture area or is empty.");
    }
    dimensions_ = size;
    stats_.width = static_cast<uint32_t>(size.Width);
    stats_.height = static_cast<uint32_t>(size.Height);
    ++stats_.generation;
    InterlockedExchange64(&shared_.header().generation, static_cast<LONG64>(stats_.generation));
    check(SetEvent(notify_));
    staging_ = nullptr;
    D3D11_TEXTURE2D_DESC desc{};
    desc.Width = stats_.width;
    desc.Height = stats_.height;
    desc.MipLevels = 1;
    desc.ArraySize = 1;
    desc.Format = DXGI_FORMAT_B8G8R8A8_UNORM;
    desc.SampleDesc.Count = 1;
    desc.Usage = D3D11_USAGE_STAGING;
    desc.CPUAccessFlags = D3D11_CPU_ACCESS_READ;
    winrt::check_hresult(device_->CreateTexture2D(&desc, nullptr, staging_.put()));
    if (pool_) pool_.Recreate(projected_, format, 3, size);
    else pool_ = wc::Direct3D11CaptureFramePool::CreateFreeThreaded(projected_, format, 3, size);
}

bool CaptureHost::start(wc::GraphicsCaptureItem const& item) {
    item_ = item;
    closed_ = item_.Closed([wake = wake_](auto const&, auto const&) noexcept {
        SetEvent(wake->closed.get());
    });
    if (revoked()) return false;
    winrt::check_hresult(D3D11CreateDevice(nullptr, D3D_DRIVER_TYPE_HARDWARE, nullptr,
        D3D11_CREATE_DEVICE_BGRA_SUPPORT, nullptr, 0, D3D11_SDK_VERSION,
        device_.put(), nullptr, context_.put()));
    dxgi_ = device_.as<IDXGIDevice2>();
    winrt::com_ptr<::IInspectable> inspectable;
    winrt::check_hresult(CreateDirect3D11DeviceFromDXGIDevice(dxgi_.get(), inspectable.put()));
    projected_ = inspectable.as<dx::Direct3D11::IDirect3DDevice>();
    configure(item.Size());
    arrived_ = pool_.FrameArrived([wake = wake_](auto const&, auto const&) noexcept {
        SetEvent(wake->frame.get());
    });
    session_ = pool_.CreateCaptureSession(item);
    if (revoked()) return false;
    session_.StartCapture();
    if (revoked()) return false;
    stats_.phase = Phase::active;
    return true;
}

void CaptureHost::checkDevice() {
    winrt::check_hresult(device_->GetDeviceRemovedReason());
    if (copyDeadline_ && GetTickCount64() >= copyDeadline_) {
        // A scheduling pause can delay this thread past a completed copy.
        auto result = WaitForSingleObject(copyDone_.get(), 0);
        if (result == WAIT_FAILED) winrt::throw_last_error();
        if (result == WAIT_TIMEOUT)
            throw winrt::hresult_error(HRESULT_FROM_WIN32(ERROR_TIMEOUT),
                L"GPU readback did not complete in one second.");
    }
}

void CaptureHost::completeCopy() {
    check(ResetEvent(copyDone_.get()));
    // Keep pumping Stop, source-close and heartbeat events while the GPU
    // works. Only map a completed copy, never wait on the immediate context.
    D3D11_MAPPED_SUBRESOURCE read{};
    auto result = context_->Map(staging_.get(), 0, D3D11_MAP_READ, D3D11_MAP_FLAG_DO_NOT_WAIT, &read);
    if (result == DXGI_ERROR_WAS_STILL_DRAWING) {
        checkDevice();
        winrt::check_hresult(dxgi_->EnqueueSetEvent(copyDone_.get()));
        return;
    }
    winrt::check_hresult(result);
    Readback mapped{context_.get(), staging_.get()};
    copyDeadline_ = 0;
    if (!publish(read)) ++stats_.dropped;
}

bool CaptureHost::publish(D3D11_MAPPED_SUBRESOURCE const& read) {
    if (revoked()) return false;
    for (size_t attempt = 0; attempt < slots; ++attempt) {
        auto index = cursor_;
        cursor_ = (cursor_ + 1) % slots;
        auto result = WaitForSingleObject(locks_[index], 0);
        if (result == WAIT_TIMEOUT) continue;
        if (result == WAIT_FAILED) winrt::throw_last_error();
        {
            Lease lease{locks_[index]};
            if (result != WAIT_OBJECT_0) winrt::throw_hresult(HRESULT_FROM_WIN32(ERROR_ABANDONED_WAIT_0));
            auto slot = shared_.base + 64 + index * stride;
            auto src = static_cast<uint8_t const*>(read.pData);
            size_t row = size_t(stats_.width) * 4;
            if (read.RowPitch < row) winrt::throw_hresult(E_UNEXPECTED);
            if (read.RowPitch == row) {
                std::memcpy(slot + 64, src, row * stats_.height);
            } else {
                for (size_t y = 0; y < stats_.height; ++y)
                    std::memcpy(slot + 64 + y * row, src + y * read.RowPitch, row);
            }
            // The source may have closed during GPU readback or the CPU copy.
            // Invalidate while the slot is still locked, before committing it.
            if (revoked()) return false;
            Frame header{stats_.captured, stats_.generation, previous_, stats_.width, stats_.height};
            std::memcpy(slot, &header, sizeof(header));
        }
        ++stats_.published;
        check(SetEvent(notify_));
        return true;
    }
    return false;
}

void CaptureHost::receive() {
    if (copyDeadline_) {
        completeCopy();
        return;
    }
    // Collapse a burst to its newest frame, without starving the message pump.
    wc::Direct3D11CaptureFrame frame{nullptr};
    for (int i = 0; i < 3; ++i) {
        auto next = pool_.TryGetNextFrame();
        if (!next) break;
        ++stats_.captured;
        if (frame) {
            frame.Close();
            ++stats_.dropped;
        }
        frame = std::move(next);
    }
    if (!frame) return;
    auto size = frame.ContentSize();
    if (size.Width < 1 || size.Height < 1) {
        frame.Close();
        ++stats_.dropped;
        if (!suspended_) {
            suspended_ = true;
            InterlockedExchange64(&shared_.header().generation, 0);
            check(SetEvent(notify_));
        }
        return;
    }
    if (suspended_ || dimensions_.Width != size.Width || dimensions_.Height != size.Height) {
        // A resize frame may be cropped to the previous texture. Never publish it.
        frame.Close();
        frame = nullptr;
        suspended_ = false;
        ++stats_.dropped;
        configure(size);
        return;
    }
    auto timestamp = frame.SystemRelativeTime().count();
    if (timestamp <= previous_) {
        frame.Close();
        ++stats_.dropped;
        return;
    }
    if (previous_) stats_.maxGap100ns = (std::max)(stats_.maxGap100ns,
        static_cast<uint64_t>(timestamp - previous_));
    previous_ = timestamp;
    {
        auto access = frame.Surface().as<::Windows::Graphics::DirectX::Direct3D11::IDirect3DDxgiInterfaceAccess>();
        winrt::com_ptr<ID3D11Texture2D> source;
        winrt::check_hresult(access->GetInterface(__uuidof(ID3D11Texture2D), source.put_void()));
        D3D11_TEXTURE2D_DESC desc{};
        source->GetDesc(&desc);
        if (desc.Width < stats_.width || desc.Height < stats_.height ||
            desc.Format != DXGI_FORMAT_B8G8R8A8_UNORM) {
            winrt::throw_hresult(E_UNEXPECTED);
        }
        D3D11_BOX region{0, 0, 0, stats_.width, stats_.height, 1};
        context_->CopySubresourceRegion(staging_.get(), 0, 0, 0, 0, source.get(), 0, &region);
    }
    frame.Close();
    copyDeadline_ = GetTickCount64() + 1000;
    winrt::check_hresult(dxgi_->EnqueueSetEvent(copyDone_.get()));
}

void CaptureHost::stop() {
    invalidate();
    if (pool_ && arrived_.value) pool_.FrameArrived(arrived_);
    if (item_ && closed_.value) item_.Closed(closed_);
    arrived_ = {};
    closed_ = {};
    if (session_) session_.Close();
    session_ = nullptr;
    if (pool_) pool_.Close();
    pool_ = nullptr;
    item_ = nullptr;
    staging_ = nullptr;
    if (context_) {
        context_->ClearState();
        context_->Flush();
    }
    context_ = nullptr;
    projected_ = nullptr;
    dxgi_ = nullptr;
    device_ = nullptr;
}
CaptureHost::~CaptureHost() noexcept {
    try { stop(); } catch (...) { /* Explicit stop reports errors. Preserve the original fault on unwind. */ }
}
}
