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
- `texture-dataset` builds an enhanced, multi-scale, split, and augmented texture dataset.
- `path-name <relative-path>` prints a JSON-compatible quoted path string.

Interactive commands show the active configuration and ask for confirmation.
Press Enter to accept the default answer.

# Configuration Files

The command configurations are in `aidesign_widgets_app_data/` during local use.
The default configurations are in `aidesign_widgets_default_configs/app_data/`.

## Texture Dataset Configuration

The `texture_dataset_config.json` file contains the following fields:

- `input_paths` is the list of source image files or folders.
  Each entry can be one very large monolithic texture file or one folder of source images.
- `input_folder` is an optional additional source image folder.
- `output_folder` is the output dataset folder path.
- `class_name` is the class subfolder name inside each split folder.
- `fragment_resolution` is the fragment height and width in pixels.
- `scale_factors` is the list of integer area-reduction factors for the scale pyramid.
- `input_margin` is the source image margin in native pixels to crop before reduction.
- `input_frame_index` is the frame index for multi-frame source images.
- `image_extensions` is the list of supported input folder image file extensions.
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
2. Run `uv run widgets texture-dataset`.
3. Review the displayed configuration and confirm the run.
4. Check the output folder for the split fragment folders, preview sheets, manifest, and log file.

# Legacy Crop Commands

The earlier `grid-crop`, `rand-crop`, and `bulk-crop` commands are replaced by the integrated
`texture-dataset` command.
The integrated command performs crop extraction, feature enhancement, quality filtering, spatial
splitting, sampling, and augmentation in one session for one or more source images.
