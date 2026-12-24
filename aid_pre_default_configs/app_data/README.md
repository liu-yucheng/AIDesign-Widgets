<!---
Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .
-->

# AIDesign-Pre-Modeling Application Data Folder

A folder that holds the subfolders and files that the AIDesign-Pre-Modeling application data needs.

# Documentation Files

Texts.

## `README.md`

This file itself.

# Configuration Files

Texts.

## `texture_dataset_config.json`

Texture dataset building configuration.

Configuration items. Type `dict[str, typing.Union[dict, list, str, bool, int, float, None]]`.

Configuration item descriptions are listed below.

- `input_paths`. Source image files or folders. Type `list[str]`.
- `input_folder`. Optional additional source image folder. Type `typing.Union[None, str]`.
- `output_folder`. Output dataset folder. Type `str`.
- `class_name`. Class subfolder name inside each split folder. Type `str`.
- `fragment_resolution`. Fragment height and width in pixels. Type `int`. Range [2, ).
- `scale_factors`. Integer area-reduction factors for the scale pyramid. Type `list[int]`. Range [1, ).
- `input_margin`. Source image margin in native pixels to crop before reduction. Type `int`. Range [0, ).
- `input_frame_index`. Frame index for multi-frame source images. Type `int`. Range [0, ).
- `image_extensions`. Supported folder image file extensions. Type `list[str]`.
- `enhancement`. Type `dict`.
  - `enabled`. Whether to apply feature enhancement. Type `bool`.
  - `pivot_color`. Red, green, and blue pivot values. Type `list[float]`. Length 3.
  - `contrast_factor`. Multiplier for channel deviations around the pivot. Type `float`. Range [0, ).
  - `target_mean`. Target mean value for each output channel. Type `float`.
  - `unsharp_radius`. Unsharp mask Gaussian blur radius. Type `float`. Range [0, ).
  - `unsharp_percent`. Unsharp mask strength percentage. Type `int`. Range [0, ).
  - `unsharp_threshold`. Minimum unsharp mask brightness difference. Type `int`. Range [0, ).
- `filters`. Type `dict`.
  - `minimum_luminance_mean`. Minimum fragment luminance mean. Type `float`.
  - `maximum_luminance_mean`. Maximum fragment luminance mean. Type `float`.
  - `flat_luminance_standard_deviation`. Flat fragment luminance standard deviation limit. Type `float`.
  - `flat_gradient_mean`. Flat fragment gradient mean limit. Type `float`.
  - `dark_luminance_threshold`. Dark pixel luminance threshold. Type `float`.
  - `dark_luminance_standard_deviation`. Dark speck fragment luminance standard deviation limit. Type `float`.
  - `maximum_warmth_mean`. Maximum fragment red-minus-blue mean. Type `float`.
- `split`. Type `dict`.
  - `block_count`. Number of spatial blocks per source image. Type `int`. Range [1, ).
  - `block_roles`. Role for each block, using `"train"`, `"val"`, or `"test"`. Type `list[str]`. Length equals `block_count`.
  - `role_shift_per_scan`. Role pattern rotation between source images. Type `int`. Range [0, ).
- `sampling`. Type `dict`.
  - `manual_seed`. Optional random seed. Type `typing.Union[None, int]`. Range [0, ).
  - `vein_rich_fraction`. Training fraction selected from vein-rich candidates. Type `float`. Range [0, 1].
  - `vein_rich_quantile`. Interest score quantile for vein-rich candidates. Type `float`. Range [0, 1].
  - `quotas`. Requested base fragment count for each role and scale factor. Type `dict`.
  - `spacing`. Initial position spacing for each role and scale factor. Type `dict`.
- `augmentation`. Type `dict`.
  - `dihedral`. Whether to save all eight dihedral variants for training fragments. Type `bool`.
- `output`. Type `dict`.
  - `compress_level`. PNG compression level. Type `int`. Range [0, 9].
  - `preview_patch_count`. Maximum preview fragment count per split. Type `int`. Range [0, ).
  - `preview_scale`. Integer preview scaling factor. Type `int`. Range [1, ).
  - `save_previews`. Whether to save preview sheets. Type `bool`.

# Result Files

Texts.

## `log.txt`

**Note:** Not present until an AIDesign-Pre-Modeling session completes.

Log.
