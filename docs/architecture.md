# AIDesign-Widgets Architecture

# Package Layout

```text
aidesign_widgets/
  __init__.py
  exes/
    widgets.py
    widgets_help.py
    widgets_info.py
    widgets_path_name.py
    widgets_texture_dataset.py
  libs/
    defaults.py
    pack_info.py
    textures/
      __init__.py
      augmentation.py
      builder.py
      candidates.py
      config.py
      config_defaults.py
      enhancement.py
      features.py
      image_output.py
      manifest.py
      positions.py
      preview.py
      sampling.py
      selection.py
      settings.py
      sources.py
    utils/
      __init__.py
      clamping.py
      json_serialization.py
      log_output.py
      random_values.py
      timed_input.py
  tests/
    test_as_blackbox.py
    test_textures.py
aidesign_widgets_default_configs/
  app_data/
  test_data/
docs/
```

# Command Layer

`aidesign_widgets/exes/widgets.py` is the main command entry point.
It reads the first argument and dispatches to one command executable in `aidesign_widgets/exes/`.

`aidesign_widgets/exes/widgets_texture_dataset.py` loads `texture_dataset_config.json` from
`aidesign_widgets_app_data/`, displays the configuration, asks for confirmation, runs the texture
dataset builder, and writes the operation log.

`widgets help`, `widgets info`, and `widgets path-name` are helper commands.

# Texture Dataset Workflow

`aidesign_widgets/libs/textures/builder.py` implements the integrated texture dataset workflow.

1. Parse and validate the configuration into the dataclasses in `settings.py`.
2. Resolve source image files from explicit `input_paths` entries and the optional `input_folder`.
   Explicit entries can be single very large monolithic image files or folders.
3. Load each source image frame with `sources.load_source_image`, crop the configured native margin,
   and convert the frame to RGB.
4. For each scale factor, apply integer area reduction, then apply contrast stretching, mean
   re-centering, and unsharp masking with `enhancement.enhance_image`.
5. Divide the reduced image into spatial blocks and select the block role from the rotated role
   pattern.
6. Use the sampling module to sample spread positions, compute fragment features, apply quality
   filters, and top up candidates when needed.
7. Select training fragments with vein-rich stratification and select validation and test
   fragments uniformly.
8. Save each selected fragment as a PNG image with `image_output.save_fragment_image`.
   For training fragments, save all eight dihedral variants with `augmentation.make_dihedral_variants`.
9. Write split preview sheets and a `manifest.json` file with `manifest.create_manifest` and
   `manifest.write_manifest`.
10. Write the operation log and timing information.

# Library Layer

`aidesign_widgets/libs/defaults.py` defines the default folder paths and configuration file names.

`aidesign_widgets/libs/pack_info.py` reads the package metadata at runtime.

`aidesign_widgets/libs/utils/` is a small utility subpackage:

- `timed_input.py` provides the `TimedInput` class.
- `json_serialization.py` provides JSON file and string load and save helpers.
- `log_output.py` provides log string, line, and flush helpers.
- `clamping.py` provides float and integer clamp helpers.
- `random_values.py` provides random boolean generation.

`aidesign_widgets/libs/textures/` is the texture dataset subpackage:

- `settings.py` defines the validated configuration dataclasses.
- `config_defaults.py` defines the default configuration values.
- `config.py` parses and validates configuration mappings into settings dataclasses.
- `sources.py` resolves source paths and loads cropped source image frames.
- `enhancement.py` applies per-channel contrast stretching, re-centering, and unsharp masking.
- `features.py` computes fragment features and applies quality filter rules.
- `augmentation.py` builds all eight dihedral fragment variants.
- `positions.py` samples spread positions with spacing relaxation fallback.
- `candidates.py` defines the fragment candidate data structure.
- `sampling.py` collects and filters candidate fragments inside one spatial block.
- `selection.py` selects candidates with optional vein-rich stratification.
- `image_output.py` saves PNG fragment images.
- `preview.py` builds fragment preview sheets.
- `manifest.py` accumulates feature statistics and writes the dataset manifest.
- `builder.py` coordinates the complete dataset building workflow.

# Configuration Storage

The default app data is in `aidesign_widgets_default_configs/app_data/`.
The local app data is in `aidesign_widgets_app_data/`.
The texture dataset configuration is `aidesign_widgets_app_data/texture_dataset_config.json`.
The command log is in `aidesign_widgets_app_data/log.txt`.

# Result Handling

The texture dataset operation writes `train/<class_name>/`, `val/<class_name>/`, and
`test/<class_name>/` PNG folders, optional `previews/` preview sheets, and `manifest.json`.
Training file names include the source image name, scale factor, block index, local index, and
dihedral variant index.
Validation and test file names include the source image name, scale factor, block index, and local
index.
