"""Timed standard input reader."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import asyncio
import sys
import threading
import typing


class TimedInput:
    """Read one line from standard input with a timeout.

    The reader runs in a child Python process so that the timeout remains platform independent.
    """

    def __init__(self) -> None:
        """Initialize the timed input reader."""
        self._input_string: typing.Union[str, None] = None
        self._subprocess_code = "input_string = input()\nprint(input_string)\n"
        self._subprocess: typing.Any = None

    async def _async_run_subprocess(self) -> None:
        """Run the child process that reads one input line."""
        self._subprocess = await asyncio.create_subprocess_exec(
            sys.executable,
            "-c",
            self._subprocess_code,
            stdin=sys.stdin,
            stdout=asyncio.subprocess.PIPE,
        )
        data = await self._subprocess.stdout.readline()
        self._input_string = data.decode("utf-8", "replace").rstrip()
        await self._subprocess.wait()

    def _take(self) -> None:
        """Run the asynchronous input operation."""
        self._subprocess = None
        asyncio.run(self._async_run_subprocess())

    def take(self, timeout: float = 5.0) -> typing.Union[str, None]:
        """Read an input string with a timeout.

        Args:
            timeout (float): Timeout length in seconds.

        Returns:
            typing.Union[str, None]: Input string, or None when the timeout elapses.
        """
        timeout_seconds = float(timeout)
        self._input_string = None
        thread = threading.Thread(target=self._take)
        thread.start()
        thread.join(timeout_seconds)

        if self._input_string is None and self._subprocess is not None:
            self._subprocess.terminate()
        return self._input_string
