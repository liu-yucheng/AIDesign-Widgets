"""Fragment feature computation and quality filtering."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import dataclasses

import numpy

from aidesign_widgets.libs.textures.settings import FilterSettings


@dataclasses.dataclass(frozen=True)
class FragmentFeatures:
    """Quality and interest features for one RGB fragment.

    Attributes:
        luminance_mean (float): Mean luminance value.
        luminance_standard_deviation (float): Luminance standard deviation.
        luminance_minimum (float): Minimum luminance value.
        luminance_maximum (float): Maximum luminance value.
        gradient_mean (float): Mean absolute luminance gradient magnitude.
        warmth_mean (float): Mean red-minus-blue value.
        warmth_minimum (float): Minimum red-minus-blue value.
        warmth_maximum (float): Maximum red-minus-blue value.
        chroma_standard_deviation (float): Red-minus-blue standard deviation.
        interest_score (float): Combined edge, warmth, and luminance variation score.
    """

    luminance_mean: float
    luminance_standard_deviation: float
    luminance_minimum: float
    luminance_maximum: float
    gradient_mean: float
    warmth_mean: float
    warmth_minimum: float
    warmth_maximum: float
    chroma_standard_deviation: float
    interest_score: float


def compute_fragment_features(fragment: numpy.ndarray) -> FragmentFeatures:
    """Compute quality and interest features for one RGB fragment.

    The interest score is
    `gradient_mean + 0.15 * warmth_mean + 0.30 * luminance_standard_deviation`.
    The score favors fragments with strong edges, warm mineral color, and luminance variation.

    Args:
        fragment (numpy.ndarray): Fragment array with shape `(height, width, 3)` and `uint8` values.

    Returns:
        FragmentFeatures: Fragment feature values.

    Raises:
        ValueError: If the fragment does not have shape `(height, width, 3)` with at least two rows and columns.
    """
    array = numpy.asarray(fragment)
    if array.ndim != 3 or array.shape[2] != 3 or array.shape[0] < 2 or array.shape[1] < 2:
        raise ValueError("fragment must have shape (height, width, 3) with at least 2 rows and columns")

    array = array.astype(numpy.float32)
    red = array[..., 0]
    green = array[..., 1]
    blue = array[..., 2]
    luminance = 0.299 * red + 0.587 * green + 0.114 * blue
    warmth = red - blue
    gradient_x = numpy.diff(luminance, axis=1)
    gradient_y = numpy.diff(luminance, axis=0)
    gradient_mean = float(numpy.mean(numpy.abs(gradient_x)) + numpy.mean(numpy.abs(gradient_y)))
    luminance_standard_deviation = float(numpy.std(luminance))
    warmth_mean = float(numpy.mean(warmth))
    interest_score = gradient_mean + 0.15 * warmth_mean + 0.30 * luminance_standard_deviation
    result = FragmentFeatures(
        luminance_mean=float(numpy.mean(luminance)),
        luminance_standard_deviation=luminance_standard_deviation,
        luminance_minimum=float(numpy.min(luminance)),
        luminance_maximum=float(numpy.max(luminance)),
        gradient_mean=gradient_mean,
        warmth_mean=warmth_mean,
        warmth_minimum=float(numpy.min(warmth)),
        warmth_maximum=float(numpy.max(warmth)),
        chroma_standard_deviation=float(numpy.std(warmth)),
        interest_score=interest_score,
    )
    return result


def is_valid_fragment(features: FragmentFeatures, filters: FilterSettings) -> bool:
    """Return whether fragment features satisfy the configured quality limits.

    A fragment is rejected when its luminance mean is outside the allowed range, when it is flat,
    when it contains a dark speck in a flat area, or when its warmth mean is too high.

    Args:
        features (FragmentFeatures): Fragment feature values.
        filters (FilterSettings): Fragment quality filter settings.

    Returns:
        bool: True when the fragment passes all quality rules.
    """
    if features.luminance_mean < filters.minimum_luminance_mean:
        return False
    if features.luminance_mean > filters.maximum_luminance_mean:
        return False
    if (
        features.luminance_standard_deviation < filters.flat_luminance_standard_deviation
        and features.gradient_mean < filters.flat_gradient_mean
    ):
        return False
    if (
        features.luminance_minimum < filters.dark_luminance_threshold
        and features.luminance_standard_deviation < filters.dark_luminance_standard_deviation
    ):
        return False
    if features.warmth_mean > filters.maximum_warmth_mean:
        return False
    return True
