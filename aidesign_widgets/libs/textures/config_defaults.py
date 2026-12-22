"""Default values for texture dataset building."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

DEFAULT_BLOCK_ROLES = ("train", "train", "val", "train", "test", "train", "train")
"""Default spatial block role pattern."""

DEFAULT_ENHANCEMENT = {
    "enabled": True,
    "pivot_color": [172.5, 170.5, 158.5],
    "contrast_factor": 2.2,
    "target_mean": 128.0,
    "unsharp_radius": 1.2,
    "unsharp_percent": 85,
    "unsharp_threshold": 2,
}
"""Default feature enhancement configuration."""

DEFAULT_FILTERS = {
    "minimum_luminance_mean": 95.0,
    "maximum_luminance_mean": 225.0,
    "flat_luminance_standard_deviation": 0.7,
    "flat_gradient_mean": 0.2,
    "dark_luminance_threshold": 60.0,
    "dark_luminance_standard_deviation": 4.0,
    "maximum_warmth_mean": 150.0,
}
"""Default fragment quality filter configuration."""

DEFAULT_IMAGE_EXTENSIONS = [".bmp", ".jpeg", ".jpg", ".png", ".tif", ".tiff"]
"""Default supported image file extensions."""

DEFAULT_OUTPUT = {
    "compress_level": 3,
    "preview_patch_count": 144,
    "preview_scale": 4,
    "save_previews": True,
}
"""Default output configuration."""

DEFAULT_SCALE_FACTORS = [8, 16, 32, 64]
"""Default multi-scale reduction factors."""

DEFAULT_SPLIT = {
    "block_count": 7,
    "block_roles": list(DEFAULT_BLOCK_ROLES),
    "role_shift_per_scan": 2,
}
"""Default spatial split configuration."""

DEFAULT_SAMPLING = {
    "manual_seed": None,
    "vein_rich_fraction": 0.30,
    "vein_rich_quantile": 0.70,
    "quotas": {},
    "spacing": {},
}
"""Default sampling configuration."""
