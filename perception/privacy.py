"""Separate local preview from fail-closed, in-memory disclosure inspection."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from threading import Event
from typing import TYPE_CHECKING

from automation.models import Rect

if TYPE_CHECKING:
    from automation.models import SnapshotResult
    from perception.fusion import Grounder, LocalImage


@dataclass(frozen=True, slots=True)
class Frame:
    number: int
    generation: int
    source_ns: int
    width: int
    height: int
    pixels: bytes = field(repr=False, compare=False)


@dataclass(frozen=True, slots=True, eq=False, repr=False)
class DisclosureGrant:
    """Trusted local approval of one public button for this exact image only.

    The controller must rule out secrets, private handoffs and overlays over
    the entire region before issuing this. Unknown safety means no grant.
    Withdraw on any change, even when the same source is later selected.
    Never build this from provider data or retain it beyond the frame.
    """

    image: LocalImage
    observation_id: str
    control_id: str
    rect: Rect
    label: str
    recipient: str
    epoch: int
    revoked: Event


@dataclass(frozen=True, slots=True)
class Filtered:
    """Only the masked image and one approved label. No titles or values."""

    frame: Frame
    label: str = field(repr=False)


def _mask(frame: Frame, region: Rect, cancelled: Event, revoked: Event) -> Frame | None:
    """Copy BGR only. Both hidden color channels and source alpha may carry data."""
    w, h = frame.width, frame.height
    if (any(type(v) is not int for v in (w, h, region.left, region.right, region.top, region.bottom))
            or not 0 <= region.left < region.right <= w
            or not 0 <= region.top < region.bottom <= h
            or w * h > 4096 * 2304 or type(frame.pixels) is not bytes
            or len(frame.pixels) != w * h * 4 or cancelled.is_set() or revoked.is_set()):
        return None
    masked = bytearray(b"\x00\x00\x00\xff") * (w * h)
    for y in range(region.top, region.bottom):
        if cancelled.is_set() or revoked.is_set():
            return None
        start = 4 * (y * w + region.left)
        end = 4 * (y * w + region.right)
        masked[start:end] = frame.pixels[start:end]
        masked[start + 3:end:4] = b"\xff" * (region.right - region.left)
    return Frame(frame.number, frame.generation, frame.source_ns, w, h, bytes(masked))


class Disclosure:
    @staticmethod
    def preview(frame: Frame, *, generation: int, revoked: bool) -> Frame | None:
        """Unmasked P02 preview, strictly local."""
        if revoked or not generation or frame.generation != generation:
            return None
        if len(frame.pixels) != 4 * frame.width * frame.height:
            raise ValueError("Unexpected preview payload length")
        return frame

    @staticmethod
    def filter(image: LocalImage, snapshot: SnapshotResult, *, grounder: Grounder,
               current: Callable[[], DisclosureGrant | None], recipient: str,
               epoch: int, cancelled: Event) -> Filtered | None:
        """Inspect a local candidate off the UI thread. No encoding or transport.

        current must return the same live approval object throughout the call.
        Grounder independently verifies the foreground view, age, owner, control
        registration and visibility. Only full, unrotated 1:1 frames qualify.
        """
        if cancelled.is_set():
            return None
        grant = current()
        if (grant is None or grant.revoked.is_set() or grant.image is not image
                or type(epoch) is not int or epoch <= 0 or type(grant.epoch) is not int
                or epoch != grant.epoch or not recipient.strip() or recipient != grant.recipient
                or grant.observation_id != snapshot.observation_id or not grant.label.strip()):
            return None
        view, frame = image.view, image.frame
        layout = view.layout
        src = layout.source
        grid = Rect(0, 0, src.right - src.left, src.bottom - src.top)
        if (layout.rotation or layout.crop != grid or layout.content != grid
                or (frame.width, frame.height) != (grid.right, grid.bottom)
                or type(frame.number) is not int or frame.number <= 0
                or type(frame.generation) is not int or frame.generation != layout.generation):
            return None
        observation = grounder.bind(snapshot, view, cancelled)
        if observation is None:
            return None
        # Never disclose the root (title), editable values or arbitrary OCR.
        children = snapshot.controls[1:]
        control = next((c for c in children if c.local_id == grant.control_id), None)
        box = grant.rect
        if (control is None or control.control_type != "Button" or control.rect != box
                or control.name != grant.label or control.value is not None):
            return None
        for other in children:
            if other is control or other.offscreen:
                continue
            r = other.rect
            if (r is None or r.left >= r.right or r.top >= r.bottom
                    or (r.left < box.right and box.left < r.right
                        and r.top < box.bottom and box.top < r.bottom)):
                return None
        target = observation.native(control).target

        def valid() -> bool:
            return (target is not None and grounder.checked(observation, target).target is target
                    and grounder.current(observation, frame.source_ns, control.local_id)
                    and current() is grant and not grant.revoked.is_set() and not cancelled.is_set())

        if not valid():
            return None
        region = Rect(box.left - src.left, box.top - src.top, box.right - src.left, box.bottom - src.top)
        masked = _mask(frame, region, cancelled, grant.revoked)
        if masked is None or not valid():
            return None
        return Filtered(masked, grant.label)

    @staticmethod
    def export_allowed() -> bool:
        # No file encoder, recording path, inference adapter or upload in this runtime.
        return False
