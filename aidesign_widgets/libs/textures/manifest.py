"""Dataset manifest creation and feature summary helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import dataclasses
import datetime
import json
import pathlib
import sys
import typing

import numpy
from PIL import Image

from aidesign_widgets.libs.textures.features import FragmentFeatures
from aidesign_widgets.libs.textures.settings import SUPPORTED_ROLES, TextureDatasetSettings


@dataclasses.dataclass
class FeatureAccumulator:
    """Accumulate fragment feature values for one split.

    Attributes:
        count (int): Fragment count.
        luminance_standard_deviation_total (float): Sum of luminance standard deviations.
        gradient_mean_total (float): Sum of gradient means.
        warmth_mean_total (float): Sum of warmth means.
        chroma_standard_deviation_total (float): Sum of chroma standard deviations.
        interest_scores (list[float]): Interest score values.
    """

    count: int = 0
    luminance_standard_deviation_total: float = 0.0
    gradient_mean_total: float = 0.0
    warmth_mean_total: float = 0.0
    chroma_standard_deviation_total: float = 0.0
    interest_scores: list[float] = dataclasses.field(default_factory=list)

    def add(self, features: FragmentFeatures) -> None:
        """Add one fragment feature record.

        Args:
            features (FragmentFeatures): Fragment feature values.
        """
        self.count += 1
        self.luminance_standard_deviation_total += features.luminance_standard_deviation
        self.gradient_mean_total += features.gradient_mean
        self.warmth_mean_total += features.warmth_mean
        self.chroma_standard_deviation_total += features.chroma_standard_deviation
        self.interest_scores.append(features.interest_score)

    def summarize(self) -> typing.Union[dict[str, float], None]:
        """Return summary statistics, or None when no fragments were recorded.

        Returns:
            typing.Union[dict[str, float], None]: Feature summary statistics.
        """
        if self.count <= 0:
            return None
        scores = numpy.asarray(self.interest_scores, dtype=numpy.float64)
        result = {
            "luminance_standard_deviation_mean": float(self.luminance_standard_deviation_total / self.count),
            "gradient_mean": float(self.gradient_mean_total / self.count),
            "warmth_mean": float(self.warmth_mean_total / self.count),
            "chroma_standard_deviation_mean": float(self.chroma_standard_deviation_total / self.count),
            "interest_score_median": float(numpy.quantile(scores, 0.5)),
            "interest_score_p90": float(numpy.quantile(scores, 0.9)),
        }
        return result


def create_manifest(
    settings: TextureDatasetSettings,
    random_seed: int,
    source_images: typing.Sequence[pathlib.Path],
    counts: dict,
    rejected_candidates: dict[str, int],
    accumulators: typing.Mapping[str, FeatureAccumulator],
) -> dict:
    """Create the dataset manifest dictionary.

    Args:
        settings (TextureDatasetSettings): Texture dataset settings.
        random_seed (int): Effective random seed.
        source_images (typing.Sequence[pathlib.Path]): Source image paths.
        counts (dict): Fragment counts by split.
        rejected_candidates (dict[str, int]): Rejected candidate counts by split.
        accumulators (typing.Mapping[str, FeatureAccumulator]): Feature accumulators by split.

    Returns:
        dict: Dataset manifest.
    """
    feature_summary: dict[str, dict[str, float]] = {}
    for role in SUPPORTED_ROLES:
        summary = accumulators[role].summarize()
        if summary is not None:
            feature_summary[role] = summary

    manifest = {
        "dataset_name": pathlib.Path(settings.output_folder).resolve().name,
        "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "random_seed": int(random_seed),
        "fragment_resolution": int(settings.fragment_resolution),
        "fragment_channel_count": 3,
        "source_images": [image_path.name for image_path in source_images],
        "scale_factors": list(settings.scale_factors),
        "scale_note": "Stack factor s means a fragment covers s * fragment_resolution native pixels per side.",
        "input_margin": int(settings.input_margin),
        "input_frame_index": int(settings.input_frame_index),
        "enhancement": dataclasses.asdict(settings.enhancement),
        "filters": dataclasses.asdict(settings.filters),
        "split_scheme": dataclasses.asdict(settings.split),
        "sampling": dataclasses.asdict(settings.sampling),
        "augmentation": {
            "train": "all 8 dihedral symmetries" if settings.augmentation.dihedral else "none",
            "val_test": "none",
        },
        "counts": counts,
        "rejected_candidates": rejected_candidates,
        "feature_summary": feature_summary,
        "output_layout": {
            "train": f"train/{settings.class_name}/",
            "val": f"val/{settings.class_name}/",
            "test": f"test/{settings.class_name}/",
        },
        "versions": {
            "python": sys.version.split()[0],
            "numpy": numpy.__version__,
            "pillow": Image.__version__,
        },
    }
    return manifest


def write_manifest(output_folder: pathlib.Path, manifest: dict) -> pathlib.Path:
    """Write the dataset manifest JSON file.

    Args:
        output_folder (pathlib.Path): Output dataset folder.
        manifest (dict): Dataset manifest.

    Returns:
        pathlib.Path: Written manifest path.
    """
    manifest_location = output_folder / "manifest.json"
    manifest_location.write_text(json.dumps(manifest, indent=4) + "\n", encoding="utf-8")
    return manifest_location
