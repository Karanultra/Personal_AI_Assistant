"""Session-scoped process lifetime and bounded cancellation."""
import asyncio
import time

from runtime.ipc import LocalChannel


class Lifecycle:
    @staticmethod
    async def close(channel: LocalChannel) -> None:
        child = channel.process
        try:
            channel.cancel.revoke()
            if child is None:
                return
            limit = time.monotonic() + 1.0
            while child.poll() is None and time.monotonic() < limit:
                await asyncio.sleep(0.01)
            if child.poll() is None:
                child.kill()
                limit = time.monotonic() + 1.0
                while child.poll() is None and time.monotonic() < limit:
                    await asyncio.sleep(0.01)
                if child.poll() is None:
                    raise TimeoutError("Capture helper exit could not be confirmed")
                raise TimeoutError("Capture helper exceeded the shutdown deadline and was terminated")
        finally:
            channel.close()
