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
  libs/
    defaults.py
    pack_info.py
    utils.py
  tests/
    test_as_blackbox.py
aidesign_widgets_default_configs/
  app_data/
  test_data/
docs/
```

# Command Layer

`aidesign_widgets/exes/widgets.py` is the main command entry point.
It reads the first argument and dispatches to one command executable in `aidesign_widgets/exes/`.

The crop command executables read their configuration from `aidesign_widgets_app_data/`.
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

# Library Layer

`aidesign_widgets/libs/defaults.py` defines the default folder paths and config file names.

`aidesign_widgets/libs/pack_info.py` reads the package metadata at runtime.

`aidesign_widgets/libs/utils.py` provides JSON input and output helpers, logging helpers, clamping helpers, random
boolean generation, and timed input.

# Configuration Storage

The default app data is in `aidesign_widgets_default_configs/app_data/`.
The local app data is in `aidesign_widgets_app_data/`.
The bulk crop backup copies are in `aidesign_widgets_app_data/bulk_crop_backups/`.
The command log is in `aidesign_widgets_app_data/log.txt`.

# Result Handling

Each crop operation writes the cropped images and a log file to the configured output path.
The output file names include the source image name and the crop position or crop index.
