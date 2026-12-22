"""Fragment candidate data structure."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import dataclasses

import numpy

from aidesign_widgets.libs.textures.features import FragmentFeatures


@dataclasses.dataclass(frozen=True)
class FragmentCandidate:
    """Candidate fragment with source position and computed features.

    Attributes:
        x_position (int): Fragment top-left horizontal position.
        y_position (int): Fragment top-left vertical position.
        fragment (numpy.ndarray): RGB fragment array.
        features (FragmentFeatures): Computed fragment features.
    """

    x_position: int
    y_position: int
    fragment: numpy.ndarray
    features: FragmentFeatures
