# AIDesign-Widgets Architecture

# Package Layout

```text
aidesign_widgets/
  __init__.py
  exes/
    widgets.py
    widgets_bulk_crop.py
    widgets_grid_crop.py
    widgets_help.py
    widgets_info.py
    widgets_path_name.py
    widgets_rand_crop.py
    widgets_texture_dataset.py
  libs/
    defaults.py
    image_features.py
    pack_info.py
    texture_dataset.py
    utils.py
  tests/
    test_as_blackbox.py
    test_image_features.py
aidesign_widgets_default_configs/
  app_data/
  test_data/
docs/
```

# Command Layer

`aidesign_widgets/exes/widgets.py` is the main command entry point.
It reads the first argument and dispatches to one command executable in `aidesign_widgets/exes/`.

The crop command executables read their configuration from `aidesign_widgets_app_data/`.
The texture dataset command executable reads `texture_dataset_config.json` from the same folder.
The configuration path, log path, and override values are parsed and verified before each crop operation.

# Grid Crop Workflow

`aidesign_widgets/exes/widgets_grid_crop.py` implements the grid crop operation.

1. Load `grid_crop_config.json`.
2. Verify the image path, output path, crop resolution, resize resolution, and crop limits.
3. Open the source image with Pillow.
4. Compute the crop positions from the start position and the crop resolution.
5. Save each crop with the requested flips, rotations, and resize operation.
6. Write the operation log and configuration to the output folder.

# Random Crop Workflow

`aidesign_widgets/exes/widgets_rand_crop.py` implements the random crop operation.

1. Load `rand_crop_config.json`.
2. Verify the image path, output path, random seed, crop resolution, and crop count.
3. Open the source image with Pillow.
4. Set the random seed from the configuration or from the system entropy.
5. Select random crop positions inside the source image.
6. Save each crop with the requested random flips, rotations, and resize operation.
7. Write the operation log and configuration to the output folder.

# Bulk Crop Workflow

`aidesign_widgets/exes/widgets_bulk_crop.py` implements the bulk crop operation.

1. Load `bulk_crop_config.json`.
2. Verify the input folder path, output folder path, and override dictionaries.
3. Back up the current grid crop and random crop configuration files.
4. Apply the override values to the matching configuration files.
5. Process every image in the input folder with the grid crop or random crop workflow.
6. Restore the original configuration files from the backup copies.

# Texture Dataset Workflow

`aidesign_widgets/exes/widgets_texture_dataset.py` implements the texture dataset building operation.

1. Load `texture_dataset_config.json`.
2. Verify the input folder, output folder, class name, fragment resolution, scale factors, enhancement, filters, split, sampling, augmentation, and output settings.
3. Resolve and sort the supported source images in the input folder.
4. Compute the spatial block role pattern for every source image.
5. For each source image and each scale factor, crop the input margin, apply integer area reduction, and apply feature enhancement.
6. Divide the reduced image into spatial blocks and select the block role from the rotated role pattern.
7. Sample spread positions inside each block, compute fragment features, reject fragments that fail the quality limits, and select vein-rich training fragments from the configured interest score quantile.
8. Save each fragment as a PNG image. Save all eight dihedral variants for training fragments when dihedral augmentation is enabled.
9. Write split preview sheets and a `manifest.json` file that records configuration, counts, feature summaries, and tool versions.
10. Write the operation log.

# Library Layer

`aidesign_widgets/libs/defaults.py` defines the default folder paths and config file names.

`aidesign_widgets/libs/pack_info.py` reads the package metadata at runtime.

`aidesign_widgets/libs/image_features.py` provides image enhancement, fragment feature computation, quality
filtering, dihedral variant generation, spread position sampling, preview sheet building, and PNG fragment saving.

`aidesign_widgets/libs/texture_dataset.py` parses the texture dataset configuration and builds the split dataset,
preview sheets, and manifest.

`aidesign_widgets/libs/utils.py` provides JSON input and output helpers, logging helpers, clamping helpers, random
boolean generation, and timed input.

# Configuration Storage

The default app data is in `aidesign_widgets_default_configs/app_data/`.
The local app data is in `aidesign_widgets_app_data/`.
The bulk crop backup copies are in `aidesign_widgets_app_data/bulk_crop_backups/`.
The texture dataset configuration is `aidesign_widgets_app_data/texture_dataset_config.json`.
The command log is in `aidesign_widgets_app_data/log.txt`.

# Result Handling

Each crop operation writes the cropped images and a log file to the configured output path.
The output file names include the source image name and the crop position or crop index.

The texture dataset operation writes `train/<class_name>/`, `val/<class_name>/`, and
`test/<class_name>/` PNG folders, optional `previews/` preview sheets, and `manifest.json`.
Training file names include the source image name, scale factor, block index, local index, and
dihedral variant index.
