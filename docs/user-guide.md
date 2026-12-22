# AIDesign-Widgets User Guide

# Installation

AIDesign-Widgets uses `uv` and Python 3.12.

1. Open a command line window in the repository root.
2. Run `uv sync`.
   This command creates `.venv`, installs `aidesign_widgets` in editable mode, and installs the dependencies.
3. Run `uv run widgets help` to verify the command installation.

# Commands

All commands run through the `widgets` console script.

```text
uv run widgets <command> ...
```

- `help` prints the command help page.
- `info` prints the package version, author, license, and description.
- `grid-crop` crops an image with grid-aligned crop positions.
- `rand-crop` crops an image with randomly selected crop positions.
- `texture-dataset` builds a multi-scale, feature-enhanced, filtered, split, and augmented texture dataset.
- `path-name <relative-path>` prints a JSON-compatible quoted path string.
- `bulk-crop grid` starts a bulk grid cropping session.
- `bulk-crop rand` starts a bulk random cropping session.

Interactive crop commands show the active configuration and ask for confirmation.
Press Enter to accept the default answer.

# Configuration Files

The command configurations are in `aidesign_widgets_app_data/` during local use.
The default configurations are in `aidesign_widgets_default_configs/app_data/`.

## Grid Crop Configuration

The `grid_crop_config.json` file contains the following fields:

- `image_location` is the input image path.
- `output_path` is the output folder path.
- `save_flips` saves flipped copies of each crop.
- `save_rotations` saves rotated copies of each crop.
- `crop_resolution` is the crop height and width in pixels.
- `resize_resolution` is the optional output resize height and width in pixels.
- `crop_quality` is the JPEG save quality.
- `start_position_x` is the horizontal start position in pixels.
- `start_position_y` is the vertical start position in pixels.
- `max_crop_count_x` is the optional horizontal crop count limit.
- `max_crop_count_y` is the optional vertical crop count limit.

## Random Crop Configuration

The `rand_crop_config.json` file contains the following fields:

- `image_location` is the input image path.
- `output_path` is the output folder path.
- `manual_seed` is the optional random seed.
- `random_flipping` enables random flipping of each crop.
- `random_rotating` enables random 180-degree rotation of each crop.
- `crop_resolution` is the crop height and width in pixels.
- `resize_resolution` is the optional output resize height and width in pixels.
- `crop_quality` is the JPEG save quality.
- `crop_count` is the number of random crops to save.

## Bulk Crop Configuration

The `bulk_crop_config.json` file contains the following fields:

- `bulk_input_path` is the input folder path.
- `bulk_output_path` is the output folder path.
- `grid_crop_config_overrides` holds the grid crop field overrides.
- `rand_crop_config_overrides` holds the random crop field overrides.

## Texture Dataset Configuration

The `texture_dataset_config.json` file contains the following fields:

- `input_folder` is the input image folder path.
- `output_folder` is the output dataset folder path.
- `class_name` is the class subfolder name inside each split folder.
- `fragment_resolution` is the fragment height and width in pixels.
- `scale_factors` is the list of integer area-reduction factors for the scale pyramid.
- `input_margin` is the source image margin in native pixels to crop before reduction.
- `image_extensions` is the list of supported input image file extensions.
- `enhancement` holds `enabled`, `pivot_color`, `contrast_factor`, `target_mean`, `unsharp_radius`,
  `unsharp_percent`, and `unsharp_threshold`.
- `filters` holds `minimum_luminance_mean`, `maximum_luminance_mean`,
  `flat_luminance_standard_deviation`, `flat_gradient_mean`, `dark_luminance_threshold`,
  `dark_luminance_standard_deviation`, and `maximum_warmth_mean`.
- `split` holds `block_count`, `block_roles`, and `role_shift_per_scan`.
- `sampling` holds `manual_seed`, `vein_rich_fraction`, `vein_rich_quantile`, `quotas`, and `spacing`.
  The `quotas` and `spacing` items map each role to an object keyed by scale factor.
- `augmentation` holds `dihedral`, which saves all eight dihedral variants for training fragments.
- `output` holds `compress_level`, `preview_patch_count`, `preview_scale`, and `save_previews`.

The texture dataset command writes `train`, `val`, and `test` ImageFolder subfolders, preview
sheets, and a `manifest.json` file that records configuration, counts, feature summaries, and
tool versions.

# Workflow

1. Edit the configuration file in `aidesign_widgets_app_data/`.
2. Run the matching command, such as `uv run widgets grid-crop` or `uv run widgets rand-crop`.
3. Review the displayed configuration and confirm the run.
4. Check the output folder for the saved crop images and the log file.

The bulk crop commands temporarily back up the single-image configuration files.
They apply the override values and process every image in the input folder.
They restore the original configuration files when the session ends.
