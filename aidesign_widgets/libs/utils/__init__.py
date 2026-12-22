"""General utility helpers.

This package provides JSON serialization, log output, clamping, random value, and timed input helpers.
"""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

from aidesign_widgets.libs.utils import clamping, json_serialization, log_output, random_values, timed_input

TimedInput = timed_input.TimedInput
"""Timed standard input reader class."""

clamp_float = clamping.clamp_float
"""Clamp a value between two float bounds."""

clamp_int = clamping.clamp_int
"""Clamp a value between two integer bounds."""

flushlogs = log_output.flushlogs
"""Flush every log file object."""

load_json = json_serialization.load_json
"""Load JSON data from a file."""

load_json_str = json_serialization.load_json_str
"""Load JSON data from a string."""

logln = log_output.logln
"""Write a line to every log file object."""

logstr = log_output.logstr
"""Write a string to every log file object."""

rand_bool = random_values.rand_bool
"""Produce a random boolean value."""

save_json = json_serialization.save_json
"""Save JSON data to a file."""

save_json_str = json_serialization.save_json_str
"""Serialize JSON data to a string."""
