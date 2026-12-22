"""Tests for the image feature engineering primitives."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import unittest

import numpy
import pytest
from PIL import Image

from aidesign_widgets.libs import image_features, texture_dataset


class TestImageFeatures(unittest.TestCase):
    """Tests for the image feature engineering primitives."""

    def test_enhance_image_recenters_and_scales_channels(self):
        """Tests that enhancement applies the channel contrast stretch and re-centering."""
        pivot_color = [100.0, 100.0, 100.0]
        image_array = numpy.empty((4, 4, 3), dtype=numpy.uint8)
        image_array[:, :, 0] = 200
        image_array[:, :, 1] = 100
        image_array[:, :, 2] = 50
        image = Image.fromarray(image_array, mode="RGB")
        enhanced = image_features.enhance_image(
            image,
            pivot_color,
            contrast_factor=2.0,
            target_mean=128.0,
            unsharp_radius=1.2,
            unsharp_percent=85,
            unsharp_threshold=2,
        )
        result = numpy.asarray(enhanced)
        expected = [255.0, 128.0, 28.0]
        for channel_index in range(3):
            assert float(result[:, :, channel_index].mean()) == pytest.approx(expected[channel_index], abs=1.0)

    def test_compute_fragment_features_and_validity(self):
        """Tests that fragment features and quality filters follow the configured rules."""
        limits = dict(texture_dataset.DEFAULT_FILTERS)

        flat_array = numpy.full((32, 32, 3), 128, dtype=numpy.uint8)
        flat_features = image_features.compute_fragment_features(flat_array)
        assert flat_features["luminance_mean"] == pytest.approx(128.0, abs=0.1)
        assert flat_features["luminance_standard_deviation"] == pytest.approx(0.0, abs=0.1)
        assert flat_features["gradient_mean"] == pytest.approx(0.0, abs=0.1)
        assert image_features.is_valid_fragment(flat_features, limits) is False

        row_indices, column_indices = numpy.indices((32, 32))
        checker = (row_indices + column_indices) % 2
        textured_array = numpy.empty((32, 32, 3), dtype=numpy.uint8)
        for channel_index in range(3):
            textured_array[:, :, channel_index] = 128 + checker * 72
        textured_features = image_features.compute_fragment_features(textured_array)
        assert textured_features["luminance_standard_deviation"] > 0.7
        assert textured_features["gradient_mean"] > 0.2
        assert textured_features["interest_score"] > 0.0
        assert image_features.is_valid_fragment(textured_features, limits) is True

        warm_array = numpy.empty((32, 32, 3), dtype=numpy.uint8)
        warm_array[:, :, 0] = 250
        warm_array[:, :, 1] = 200
        warm_array[:, :, 2] = 20
        warm_features = image_features.compute_fragment_features(warm_array)
        assert warm_features["warmth_mean"] > limits["maximum_warmth_mean"]
        assert image_features.is_valid_fragment(warm_features, limits) is False

        speck_array = numpy.full((32, 32, 3), 100, dtype=numpy.uint8)
        speck_array[0, 0, :] = 50
        speck_features = image_features.compute_fragment_features(speck_array)
        assert speck_features["luminance_minimum"] < limits["dark_luminance_threshold"]
        assert speck_features["luminance_standard_deviation"] < limits["dark_luminance_standard_deviation"]
        assert image_features.is_valid_fragment(speck_features, limits) is False

    def test_make_dihedral_variants(self):
        """Tests that the dihedral variants contain all eight distinct symmetries."""
        fragment = numpy.arange(3 * 4 * 3, dtype=numpy.uint8).reshape((3, 4, 3))
        variants = image_features.make_dihedral_variants(fragment)
        assert len(variants) == 8
        assert variants[0].reshape(-1).tolist() == pytest.approx(fragment.reshape(-1).tolist())
        assert variants[1].reshape(-1).tolist() == pytest.approx(fragment[:, ::-1].reshape(-1).tolist())
        assert variants[2].reshape(-1).tolist() == pytest.approx(fragment[::-1, :].reshape(-1).tolist())
        assert variants[3].reshape(-1).tolist() == pytest.approx(fragment[::-1, ::-1].reshape(-1).tolist())
        assert variants[6].reshape(-1).tolist() == pytest.approx(fragment.transpose(1, 0, 2).reshape(-1).tolist())
        assert len({variant.tobytes() for variant in variants}) == 8

    def test_sample_spread_positions_and_fallback(self):
        """Tests that position sampling is deterministic, bounded, and spaced."""
        random_generator = numpy.random.default_rng(7)
        positions = image_features.sample_spread_positions(random_generator, 0, 200, 0, 100, 20, 20)
        second_generator = numpy.random.default_rng(7)
        second_positions = image_features.sample_spread_positions(second_generator, 0, 200, 0, 100, 20, 20)
        assert positions == second_positions
        assert len(positions) == 20
        assert len(set(positions)) == 20
        for x_position, y_position in positions:
            assert 0 <= x_position <= 200
            assert 0 <= y_position <= 100
        for first_index, first_position in enumerate(positions):
            for second_position in positions[first_index + 1 :]:
                distance = max(
                    abs(first_position[0] - second_position[0]),
                    abs(first_position[1] - second_position[1]),
                )
                assert distance >= 20

        fallback_generator = numpy.random.default_rng(3)
        fallback_positions = image_features.sample_positions_with_fallback(fallback_generator, 0, 9, 0, 9, 150, 5)
        assert len(fallback_positions) == 100
        assert len(set(fallback_positions)) == 100
        for x_position, y_position in fallback_positions:
            assert 0 <= x_position <= 9
            assert 0 <= y_position <= 9

    def test_build_preview_sheet(self):
        """Tests that the preview sheet has the expected size and fragment placement."""
        fragments = [
            numpy.full((4, 4, 3), 10, dtype=numpy.uint8),
            numpy.full((4, 4, 3), 20, dtype=numpy.uint8),
            numpy.full((4, 4, 3), 30, dtype=numpy.uint8),
        ]
        sheet = image_features.build_preview_sheet(
            fragments,
            patches_per_row=2,
            preview_scale=2,
            gap_pixels=3,
            background_value=5,
        )
        assert sheet.shape == (25, 25, 3)
        assert float(sheet[0, 0, 0]) == pytest.approx(5.0)
        assert float(sheet[3, 3, 0]) == pytest.approx(10.0)
        assert float(sheet[3, 14, 0]) == pytest.approx(20.0)
        assert float(sheet[14, 3, 0]) == pytest.approx(30.0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
