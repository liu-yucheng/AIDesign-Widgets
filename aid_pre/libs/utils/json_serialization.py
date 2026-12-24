"""JSON serialization helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import json
import typing


def _normalize_value(value: typing.Any) -> typing.Any:
    """Convert a value to a basic JSON-compatible Python type.

    Args:
        value (typing.Any): Input value.

    Returns:
        typing.Any: Normalized dictionary, list, string, boolean, integer, float, or None value.
    """
    if isinstance(value, dict):
        return dict(value)
    if isinstance(value, list):
        return list(value)
    if isinstance(value, str):
        return str(value)
    if isinstance(value, bool):
        return bool(value)
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float):
        return float(value)
    if value is None:
        return None
    return None


def load_json(from_file: typing.Any) -> typing.Any:
    """Load JSON data from a file.

    Args:
        from_file (typing.Any): JSON file location.

    Returns:
        typing.Any: Loaded JSON value.
    """
    from_file = str(from_file)
    handle = open(from_file, "r", encoding="utf-8")
    try:
        result = _normalize_value(json.load(handle))
    finally:
        handle.close()
    return result


def save_json(from_object: typing.Any, to_file: typing.Any) -> None:
    """Save JSON data to a file.

    Args:
        from_object (typing.Any): JSON-serializable value.
        to_file (typing.Any): JSON file location.
    """
    normalized = _normalize_value(from_object)
    to_file = str(to_file)
    handle = open(to_file, "w+", encoding="utf-8")
    try:
        json.dump(normalized, handle, indent=4)
    finally:
        handle.close()


def load_json_str(from_string: typing.Any) -> typing.Any:
    """Load JSON data from a string.

    Args:
        from_string (typing.Any): JSON string.

    Returns:
        typing.Any: Loaded JSON value.
    """
    from_string = str(from_string)
    result = _normalize_value(json.loads(from_string))
    return result


def save_json_str(from_object: typing.Any) -> str:
    """Serialize JSON data to a string.

    Args:
        from_object (typing.Any): JSON-serializable value.

    Returns:
        str: JSON string.
    """
    normalized = _normalize_value(from_object)
    result = json.dumps(normalized, indent=4)
    return result
