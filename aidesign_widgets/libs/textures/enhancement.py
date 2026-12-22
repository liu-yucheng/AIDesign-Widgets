"""Image feature enhancement primitives."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import numpy
from PIL import Image, ImageFilter

from aidesign_widgets.libs.textures.settings import EnhancementSettings


def enhance_image(image: Image.Image, enhancement: EnhancementSettings) -> Image.Image:
    """Apply per-channel contrast stretch, mean re-centering, and unsharp masking.

    The output value of channel `c` is
    `(value - pivot_color[c]) * contrast_factor + target_mean`.
    The output is clamped to the 8-bit image range before unsharp masking.

    Args:
        image (PIL.Image.Image): Input image.
        enhancement (EnhancementSettings): Feature enhancement settings.

    Returns:
        PIL.Image.Image: Enhanced RGB image.
    """
    pivot = numpy.asarray(enhancement.pivot_color, dtype=numpy.float32)
    array = numpy.asarray(image.convert("RGB"), dtype=numpy.float32)
    array = (array - pivot) * float(enhancement.contrast_factor) + float(enhancement.target_mean)
    array = numpy.clip(array, 0.0, 255.0).astype(numpy.uint8)
    result = Image.fromarray(array, mode="RGB")
    result = result.filter(
        ImageFilter.UnsharpMask(
            radius=float(enhancement.unsharp_radius),
            percent=int(enhancement.unsharp_percent),
            threshold=int(enhancement.unsharp_threshold),
        )
    )
    return result
