""" "widgets texture-dataset" command executable."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import copy
import datetime
import sys
import traceback
import typing
from os import path as os_path

from aidesign_widgets.libs import defaults, texture_dataset, utils

brief_usage = "widgets texture-dataset"
"""Brief usage."""

usage = rf"""

Usage: {brief_usage}
Help: widgets help

""".strip()
"""Usage."""

timeout = float(30)
"""Timeout in seconds."""

info = rf"""

"{brief_usage}" command config:
{{}}
-
Please confirm the above config file contents
Do you want to continue? [ Y (Yes) | n (no) ]: < default: Yes, timeout: {timeout} seconds >

""".strip()
"""Primary info to display."""

will_start_info = r"""

Will start dataset building
---- The following will be logged to: {} ----

""".strip()
"""Info to display before dataset building starts."""

stopped_info = r"""

---- The above has been logged to: {} ----
Dataset building stopped

""".strip()
"""Info to display after dataset building stops."""

completed_info = r"""

---- The above has been logged to: {} ----
Dataset building completed

""".strip()
"""Info to display after dataset building completes."""

aborted_info = r"""

Aborted the dataset building process

""".strip()
"""Info to display when the user aborts the dataset building process."""

too_many_args_info = rf"""

"{brief_usage}" gets too many arguments
Expects 0 arguments; Gets {{}} arguments
{usage}

""".strip()
"""Info to display when the executable gets too many arguments."""

argv_copy = None
"""Consumable copy of sys.argv."""
config_loc = None
"""Config location."""
log_loc = None
"""Log location."""


def _prep_and_build(logs: list[typing.IO]) -> None:
    """Prepare the configuration and build the texture dataset.

    Args:
        logs (list[typing.IO]): Log file objects.
    """
    global config_loc
    config = utils.load_json(config_loc)
    manifest = texture_dataset.build_texture_dataset(config, logs)
    utils.logln(logs, f"Built texture dataset: {manifest['dataset_name']}")


def _start_building() -> None:
    """Start the dataset building."""
    global log_loc
    start_time = datetime.datetime.now()
    log_file: typing.IO = open(log_loc, "a+", encoding="utf-8")
    all_logs = [sys.stdout, log_file]
    error_logs = [sys.stderr, log_file]
    utils.logln(all_logs, "AIDesign-Widgets texture dataset building\n-")

    try:
        _prep_and_build(all_logs)
    except BaseException as base_exception:
        utils.logstr(error_logs, traceback.format_exc())
        end_time = datetime.datetime.now()
        execution_time = end_time - start_time
        utils.logln(all_logs, f"-\nExecution stopped after: {execution_time} (days, hours: minutes: seconds)\n-")
        log_file.close()
        raise base_exception

    end_time = datetime.datetime.now()
    execution_time = end_time - start_time
    utils.logln(all_logs, f"-\nExecution time: {execution_time} (days, hours: minutes: seconds)\n-")
    log_file.close()


def run() -> None:
    """Run the executable as a command."""
    global argv_copy
    global config_loc
    global log_loc
    argv_copy_length = len(argv_copy)

    if argv_copy_length == 0:
        config_loc = os_path.join(defaults.app_data_path, defaults.texture_dataset_config_name)
        print(info.format(config_loc))
        timed_input = utils.TimedInput()
        answer = timed_input.take(timeout)

        if answer is None:
            answer = "Yes"
            print(f"\n{answer} (timeout)")
        elif len(answer) <= 0:
            answer = "Yes"
            print(f"{answer} (default)")
        print("-")

        if answer.lower() == "yes" or answer.lower() == "y":
            log_loc = os_path.join(defaults.app_data_path, "log.txt")
            print(will_start_info.format(log_loc))
            try:
                _start_building()
            except BaseException as base_exception:
                if isinstance(base_exception, SystemExit):
                    exit_code = base_exception.code
                else:
                    exit_code = 1
                print(stopped_info.format(log_loc), file=sys.stderr)
                sys.exit(exit_code)
            print(completed_info.format(log_loc))
        else:
            print(aborted_info)
        sys.exit(0)
    else:
        print(too_many_args_info.format(argv_copy_length), file=sys.stderr)
        sys.exit(1)


def main() -> None:
    """Start the executable."""
    global argv_copy
    argv_length = len(sys.argv)
    assert argv_length >= 1
    argv_copy = copy.deepcopy(sys.argv)
    argv_copy.pop(0)
    run()


if __name__ == "__main__":
    main()
