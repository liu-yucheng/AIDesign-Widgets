"""Source image discovery and loading helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import pathlib
import typing

from PIL import Image


def allow_large_images() -> None:
    """Disable the Pillow decompression bomb pixel limit for large source images."""
    Image.MAX_IMAGE_PIXELS = 65535 * 65535


def resolve_input_images(
    input_paths: typing.Sequence[str],
    input_folder: typing.Union[str, None],
    image_extensions: typing.Sequence[str],
) -> list[pathlib.Path]:
    """Resolve source image files from explicit paths and an optional folder.

    Explicit file paths are accepted as source images. Folder entries are searched for files
    whose extension matches `image_extensions`.

    Args:
        input_paths (typing.Sequence[str]): Source image files or folders.
        input_folder (typing.Union[str, None]): Optional additional source folder.
        image_extensions (typing.Sequence[str]): Supported folder image extensions.

    Returns:
        list[pathlib.Path]: Sorted unique source image paths.

    Raises:
        ValueError: If a path does not exist or no source images are found.
    """
    entries = [str(path) for path in input_paths]
    if input_folder is not None and len(str(input_folder).strip()) > 0:
        entries.append(str(input_folder))
    if not entries:
        raise ValueError("input_paths or input_folder must specify at least one source image or folder")

    extension_set = {str(extension).lower() for extension in image_extensions}
    collected: list[pathlib.Path] = []
    for entry in entries:
        path = pathlib.Path(entry).resolve()
        if path.is_dir():
            for candidate in sorted(path.iterdir(), key=lambda item: item.name):
                if candidate.is_file() and candidate.suffix.lower() in extension_set:
                    collected.append(candidate)
        elif path.is_file():
            collected.append(path)
        else:
            raise ValueError(f"input path does not exist: {path}")

    unique_images = sorted(set(collected), key=lambda item: (item.name.lower(), str(item)))
    if not unique_images:
        raise ValueError("no source images were found in the configured input paths")
    return unique_images


def load_source_image(
    image_path: pathlib.Path,
    frame_index: int = 0,
    input_margin: int = 16,
) -> Image.Image:
    """Load one source image frame, crop the margin, and convert it to RGB.

    Args:
        image_path (pathlib.Path): Source image path.
        frame_index (int): Frame index for multi-frame source images.
        input_margin (int): Margin in native pixels to crop from each side.

    Returns:
        PIL.Image.Image: Cropped RGB source image.

    Raises:
        ValueError: If the requested frame index does not exist.
    """
    frame = max(0, int(frame_index))
    with Image.open(str(image_path)) as source_image:
        if frame > 0:
            try:
                source_image.seek(frame)
            except (EOFError, AttributeError) as error:
                raise ValueError(f"input_frame_index {frame} does not exist in {image_path.name}") from error
        width, height = source_image.size
        margin = min(max(0, int(input_margin)), max(0, (min(width, height) - 1) // 2))
        crop_box = (margin, margin, width - margin, height - margin)
        result = source_image.crop(crop_box).convert("RGB")
    return result
