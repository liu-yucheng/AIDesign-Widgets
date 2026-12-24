"""Source image output name helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import pathlib
import re
import typing


def sanitize_name(name: str) -> str:
    """Sanitize a source image name for use in output file names.

    Args:
        name (str): Source image name.

    Returns:
        str: Sanitized name that contains only letters, digits, dashes, and underscores.
    """
    result = re.sub(r"[^0-9A-Za-z_-]+", "-", str(name)).strip("-")
    if not result:
        result = "image"
    return result


def make_unique_image_names(image_paths: typing.Sequence[pathlib.Path]) -> list[str]:
    """Create unique sanitized output name prefixes for source images.

    Args:
        image_paths (typing.Sequence[pathlib.Path]): Source image paths.

    Returns:
        list[str]: Unique sanitized name prefixes.
    """
    used_names: set[str] = set()
    results: list[str] = []
    for image_path in image_paths:
        base_name = sanitize_name(image_path.stem)
        candidate_name = base_name
        suffix = 2
        while candidate_name in used_names:
            candidate_name = f"{base_name}-{suffix}"
            suffix += 1
        used_names.add(candidate_name)
        results.append(candidate_name)
    return results
