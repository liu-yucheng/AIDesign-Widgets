"""Log output helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import typing


def logstr(logs: typing.Iterable[typing.IO], string: str = "") -> None:
    """Write a string to every log file object.

    Args:
        logs (typing.Iterable[typing.IO]): Log file objects.
        string (str): String to write.
    """
    text = str(string)
    for log in list(logs):
        log.write(text)


def logln(logs: typing.Iterable[typing.IO], line: str = "") -> None:
    """Write a line to every log file object.

    Args:
        logs (typing.Iterable[typing.IO]): Log file objects.
        line (str): Line to write.
    """
    text = str(line) + "\n"
    for log in list(logs):
        log.write(text)


def flushlogs(logs: typing.Iterable[typing.IO]) -> None:
    """Flush every log file object.

    Args:
        logs (typing.Iterable[typing.IO]): Log file objects.
    """
    for log in list(logs):
        log.flush()
