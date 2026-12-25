"""Session-scoped process lifetime and bounded cancellation."""
import asyncio
import subprocess
import time

from runtime.ipc import LocalChannel


class Lifecycle:
    @staticmethod
    async def close(channel: LocalChannel) -> None:
        child = channel.process
        try:
            try:
                channel.cancel.revoke()
            finally:
                # A failed SetEvent must not strand the owned helper.
                if child is not None and not await Lifecycle._wait_for_exit(child):
                    child.kill()
                    if not await Lifecycle._wait_for_exit(child):
                        raise TimeoutError("Capture helper exit could not be confirmed")
                    raise TimeoutError("Capture helper exceeded the shutdown deadline and was terminated")
        finally:
            channel.close()

    @staticmethod
    async def _wait_for_exit(child: subprocess.Popen) -> bool:
        limit = time.monotonic() + 1.0
        while child.poll() is None and time.monotonic() < limit:
            await asyncio.sleep(0.01)
        return child.poll() is not None
