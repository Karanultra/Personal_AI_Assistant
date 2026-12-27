#pragma once
#include "../common/channel.hpp"
#include <d3d11.h>
#include <dxgi1_2.h>
#include <winrt/Windows.Foundation.h>
#include <winrt/Windows.Graphics.h>
#include <winrt/Windows.Graphics.Capture.h>
#include <winrt/Windows.Graphics.DirectX.h>
#include <winrt/Windows.Graphics.DirectX.Direct3D11.h>
#include <windows.graphics.directx.direct3d11.interop.h>
#include <memory>

namespace capture {
namespace wc = winrt::Windows::Graphics::Capture;
namespace dx = winrt::Windows::Graphics::DirectX;
using Size = winrt::Windows::Graphics::SizeInt32;

struct Wake {
    winrt::handle frame{makeEvent()};
    winrt::handle closed{makeEvent(true)};
};

// The STA pump owns every projected object and the immediate device context.
// WGC callbacks only signal kernel events, including during shutdown.
class CaptureHost {
    SharedView& shared_;
    Status& stats_;
    std::array<HANDLE, slots> locks_;
    HANDLE notify_;
    HANDLE stop_;
    HANDLE parent_;
    std::shared_ptr<Wake> wake_ = std::make_shared<Wake>();
    winrt::handle copyDone_{makeEvent(true)};
    winrt::com_ptr<IDXGIDevice2> dxgi_;
    winrt::com_ptr<ID3D11Device> device_;
    winrt::com_ptr<ID3D11DeviceContext> context_;
    winrt::com_ptr<ID3D11Texture2D> staging_;
    dx::Direct3D11::IDirect3DDevice projected_{nullptr};
    wc::GraphicsCaptureItem item_{nullptr};
    wc::Direct3D11CaptureFramePool pool_{nullptr};
    wc::GraphicsCaptureSession session_{nullptr};
    winrt::event_token arrived_{}, closed_{};
    Size dimensions_{};
    size_t cursor_ = 0;
    int64_t previous_ = 0;
    ULONGLONG copyDeadline_ = 0;
    bool suspended_ = false;
    static constexpr auto format = dx::DirectXPixelFormat::B8G8R8A8UIntNormalized;
    bool revoked();
    void invalidate() noexcept;
    void configure(Size size);
    bool publish(D3D11_MAPPED_SUBRESOURCE const& read);
    void completeCopy();
public:
    CaptureHost(SharedView& view, Status& stats, std::array<HANDLE, slots> locks,
                HANDLE notify, HANDLE cancel, HANDLE parent)
        : shared_(view), stats_(stats), locks_(locks), notify_(notify), stop_(cancel), parent_(parent) {}
    ~CaptureHost() noexcept;
    bool start(wc::GraphicsCaptureItem const& item);
    void receive();
    void stop();
    void checkDevice();
    // Do not consume a new frame signal until the single staging texture
    // is available again. The next receive collapses the queued burst.
    HANDLE frameEvent() const { return copyDeadline_ ? copyDone_.get() : wake_->frame.get(); }
    HANDLE closedEvent() const { return wake_->closed.get(); }
};
}
