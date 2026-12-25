""" "aid-pre" command executable."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import copy
import importlib
import sys

from aid_pre.libs import pack_info

# Aliases

_argv = sys.argv
_deepcopy = copy.deepcopy
_exit = sys.exit
_stderr = sys.stderr

# -

brief_usage = "aid-pre <command> ..."
"""Brief usage."""

usage = rf"""

Usage: {brief_usage}
Help: aid-pre help

""".strip()
"""Usage."""

info = rf"""

AIDesign-Pre-Modeling (aid-pre) {pack_info.ver}
{usage}

""".strip()
"""Primary info to display."""

unknown_cmd_info = rf"""

"{brief_usage}" gets an unknown command: {{}}
{usage}

""".strip()
"""Info to display when getting an unknown command."""

unknown_arg_info = rf"""

"{brief_usage}" gets an unknown argument: {{}}
{usage}

""".strip()
"""Info to display when getting an unknown argument."""

argv_copy = None
"""Consumable copy of sys.argv."""


def _run_command():
    """Run the command."""
    global argv_copy
    argv_copy = list(argv_copy)

    assert len(argv_copy) > 0

    command = argv_copy.pop(0)
    command = str(command)

    if len(command) <= 0:
        print(unknown_cmd_info.format(command), file=_stderr)
        _exit(1)
    elif command[0] == "-":
        print(unknown_arg_info.format(command), file=_stderr)
        _exit(1)
    elif command == "help":
        help_command = importlib.import_module("aid_pre.exes.help")
        help_command.argv_copy = argv_copy
        help_command.run()
    elif command == "path-name":
        path_name_command = importlib.import_module("aid_pre.exes.path_name")
        path_name_command.argv_copy = argv_copy
        path_name_command.run()
    elif command == "texture-dataset":
        texture_dataset_command = importlib.import_module("aid_pre.exes.texture_dataset")
        texture_dataset_command.argv_copy = argv_copy
        texture_dataset_command.run()
    elif command == "info":
        info_command = importlib.import_module("aid_pre.exes.info")
        info_command.argv_copy = argv_copy
        info_command.run()
    else:
        print(unknown_cmd_info.format(command), file=_stderr)
        _exit(1)
    # end if


def main():
    """Starts the executable."""
    global argv_copy
    argv_length = len(_argv)

    assert argv_length >= 1

    if argv_length == 1:
        print(info)
        _exit(0)
    else:  # elif argv_length > 1:
        argv_copy = _deepcopy(_argv)
        argv_copy.pop(0)
        _run_command()


if __name__ == "__main__":
    main()
