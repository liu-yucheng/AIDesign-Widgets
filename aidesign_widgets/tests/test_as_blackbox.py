"""Executable that tests the application as a black box."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import asyncio
import json
import os
import pathlib
import re
import shutil
import threading
import typing
import unittest

_TIMEOUT_SECONDS = float(30)
_TEST_DATA_PATH = pathlib.Path(__file__).resolve().parents[2] / ".aidesign_widgets_test_data"
_REPOSITORY_PATH = pathlib.Path(__file__).resolve().parents[2]
_DEFAULT_DATA_PATH = _REPOSITORY_PATH / "aidesign_widgets_default_configs" / "test_data"
_APP_DATA_PATH = _REPOSITORY_PATH / "aidesign_widgets_app_data"
_TEXTURE_CONFIG_PATH = _APP_DATA_PATH / "texture_dataset_config.json"
_DEFAULT_TEXTURE_CONFIG_PATH = _DEFAULT_DATA_PATH / "app_data" / "texture_dataset_config.json"
_BACKUP_TEXTURE_CONFIG_PATH = _TEST_DATA_PATH / "texture_dataset_config_backup.json"
_TEXTURE_DATASET_PATH = _TEST_DATA_PATH / "texture_dataset"
_LOG_PATH = _TEST_DATA_PATH / "log.txt"
_SOURCE_PATH = _DEFAULT_DATA_PATH / "texture_sources"


def _fix_newline_format(text: str) -> str:
    """Normalize newline characters to line feed.

    Args:
        text (str): Input text.

    Returns:
        str: Text with line feed newlines.
    """
    result = str(text).replace("\r\n", "\n").replace("\r", "\n")
    return result


async def _async_run_command(command: str, instruction: str = "") -> tuple[int, str, str]:
    """Run a shell command asynchronously.

    Args:
        command (str): Shell command.
        instruction (str): Standard input text.

    Returns:
        tuple[int, str, str]: Exit code, standard output, and standard error.
    """
    subprocess = await asyncio.create_subprocess_shell(
        cmd=str(command),
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    out, err = await subprocess.communicate(str(instruction).encode("utf-8", "replace"))
    exit_code = await subprocess.wait()
    return (
        exit_code,
        _fix_newline_format(out.decode("utf-8", "replace")),
        _fix_newline_format(err.decode("utf-8", "replace")),
    )


def _run_command(command: str, instruction: str = "") -> tuple[int, str, str]:
    """Run a shell command.

    Args:
        command (str): Shell command.
        instruction (str): Standard input text.

    Returns:
        tuple[int, str, str]: Exit code, standard output, and standard error.
    """
    result = asyncio.run(_async_run_command(command, instruction))
    return result


class _FunctionThread(threading.Thread):
    """Thread that stores the return value of a target function."""

    def __init__(self, target: typing.Callable, args: tuple = ()) -> None:
        """Initialize the thread.

        Args:
            target (typing.Callable): Target function.
            args (tuple): Target function arguments.
        """
        super().__init__(daemon=True)
        self._target_function = target
        self._target_arguments = args
        self._result: typing.Any = None

    def run(self) -> None:
        """Run the target function."""
        self._result = self._target_function(*self._target_arguments)

    def join(self, timeout: typing.Union[float, None] = None) -> typing.Any:
        """Join the thread and return the target result.

        Args:
            timeout (typing.Union[float, None]): Timeout length in seconds.

        Returns:
            typing.Any: Target function return value.
        """
        super().join(timeout=timeout)
        return self._result


def _load_json(location: typing.Any) -> dict:
    """Load a JSON file.

    Args:
        location (typing.Any): JSON file location.

    Returns:
        dict: Loaded JSON object.
    """
    handle = open(str(location), "r", encoding="utf-8")
    try:
        result = dict(json.load(handle))
    finally:
        handle.close()
    return result


def _save_json(value: dict, location: typing.Any) -> None:
    """Save a JSON file.

    Args:
        value (dict): JSON object.
        location (typing.Any): JSON file location.
    """
    handle = open(str(location), "w", encoding="utf-8")
    try:
        json.dump(dict(value), handle, indent=4)
    finally:
        handle.close()


class _BlackBoxTestCase(unittest.TestCase):
    """Black box test case with logging and configuration backup helpers."""

    def setUp(self) -> None:
        """Set up the test case."""
        super().setUp()
        pathlib.Path(_TEST_DATA_PATH).mkdir(parents=True, exist_ok=True)
        self.log_handle = open(str(_LOG_PATH), "a+", encoding="utf-8")
        self.log_handle.write(f"\n- Test case {type(self).__name__}\n\n")

    def tearDown(self) -> None:
        """Tear down the test case."""
        super().tearDown()
        self.log_handle.write(f"\n- End of test case {type(self).__name__}\n\n")
        self.log_handle.flush()
        self.log_handle.close()

    def run_command(self, command: str, instruction: str = "") -> tuple[bool, int, str, str]:
        """Run a command in a thread with the test timeout.

        Args:
            command (str): Shell command.
            instruction (str): Standard input text.

        Returns:
            tuple[bool, int, str, str]: Timed out switch, exit code, standard output, and standard error.
        """
        thread = _FunctionThread(target=_run_command, args=(command, instruction))
        thread.start()
        result = thread.join(_TIMEOUT_SECONDS)
        timed_out = thread.is_alive()
        exit_code, out, err = result
        self.log_handle.write(f'--- "{command}" stdout\n{out}\n')
        self.log_handle.write(f'--- "{command}" stderr\n{err}\n')
        return timed_out, exit_code, out, err

    def backup_texture_config(self) -> None:
        """Back up the local texture dataset configuration and load defaults."""
        if _TEXTURE_CONFIG_PATH.exists():
            _save_json(_load_json(_TEXTURE_CONFIG_PATH), _BACKUP_TEXTURE_CONFIG_PATH)
        _save_json(_load_json(_DEFAULT_TEXTURE_CONFIG_PATH), _TEXTURE_CONFIG_PATH)

    def restore_texture_config(self) -> None:
        """Restore the local texture dataset configuration."""
        if _BACKUP_TEXTURE_CONFIG_PATH.exists():
            _save_json(_load_json(_BACKUP_TEXTURE_CONFIG_PATH), _TEXTURE_CONFIG_PATH)
            os.remove(_BACKUP_TEXTURE_CONFIG_PATH)
        elif _TEXTURE_CONFIG_PATH.exists():
            os.remove(_TEXTURE_CONFIG_PATH)


class TestWidgetsHelp(_BlackBoxTestCase):
    """Tests for the "widgets help" command."""

    def test_norm(self) -> None:
        """Test the normal use case."""
        timed_out, exit_code, out, _ = self.run_command("widgets help")
        self.assertFalse(timed_out)
        self.assertEqual(exit_code, 0)
        self.assertIn("texture-dataset", out)


class TestWidgetsInfo(_BlackBoxTestCase):
    """Tests for the "widgets info" command."""

    def test_norm(self) -> None:
        """Test the normal use case."""
        timed_out, exit_code, out, _ = self.run_command("widgets info")
        self.assertFalse(timed_out)
        self.assertEqual(exit_code, 0)
        self.assertIn("aidesign-widgets", out)


class TestWidgetsPathName(_BlackBoxTestCase):
    """Tests for the "widgets path-name" command."""

    def test_norm(self) -> None:
        """Test the normal use case."""
        command = f"widgets path-name {_REPOSITORY_PATH}"
        timed_out, exit_code, out, _ = self.run_command(command)
        self.assertFalse(timed_out)
        self.assertEqual(exit_code, 0)
        self.assertIn(_REPOSITORY_PATH.name, out)


class TestWidgetsTextureDataset(_BlackBoxTestCase):
    """Tests for the "widgets texture-dataset" command."""

    def setUp(self) -> None:
        """Set up the test case."""
        super().setUp()
        self.backup_texture_config()
        shutil.rmtree(_TEXTURE_DATASET_PATH, ignore_errors=True)
        config = _load_json(_TEXTURE_CONFIG_PATH)
        config["input_paths"] = [str(_SOURCE_PATH / "source_1.jpg"), str(_SOURCE_PATH / "source_2.jpg")]
        config["output_folder"] = str(_TEXTURE_DATASET_PATH)
        _save_json(config, _TEXTURE_CONFIG_PATH)

    def tearDown(self) -> None:
        """Tear down the test case."""
        self.restore_texture_config()
        shutil.rmtree(_TEXTURE_DATASET_PATH, ignore_errors=True)
        super().tearDown()

    def test_norm(self) -> None:
        """Test the normal use case with multiple monolithic source files."""
        timed_out, exit_code, _, _ = self.run_command("widgets texture-dataset", "\n")
        self.assertFalse(timed_out)
        self.assertEqual(exit_code, 0)

        train_path = _TEXTURE_DATASET_PATH / "train" / "texture"
        val_path = _TEXTURE_DATASET_PATH / "val" / "texture"
        test_path = _TEXTURE_DATASET_PATH / "test" / "texture"
        previews_path = _TEXTURE_DATASET_PATH / "previews"
        manifest_path = _TEXTURE_DATASET_PATH / "manifest.json"
        for directory in [train_path, val_path, test_path, previews_path]:
            self.assertTrue(directory.is_dir(), f"{directory} is not a directory")

        train_pattern = re.compile(r".*_s(2|4)_b\d{2}_\d{3}_a[0-7]\.png")
        held_out_pattern = re.compile(r".*_s(2|4)_b\d{2}_\d{3}\.png")
        for directory, pattern in [
            (train_path, train_pattern),
            (val_path, held_out_pattern),
            (test_path, held_out_pattern),
        ]:
            names = os.listdir(directory)
            self.assertTrue(len(names) > 0, f"No generated files found in {directory}")
            for name in names:
                self.assertIsNotNone(pattern.match(name), f"File name {name} does not match {pattern}")

        for preview_name in ["train_preview.png", "val_preview.png", "test_preview.png"]:
            self.assertTrue((previews_path / preview_name).is_file())

        manifest = _load_json(manifest_path)
        self.assertEqual(manifest["random_seed"], 20261222)
        self.assertEqual(manifest["fragment_resolution"], 16)
        self.assertEqual(manifest["source_images"], ["source_1.jpg", "source_2.jpg"])
        self.assertTrue(manifest["counts"]["train"]["files"] > 0)
        self.assertTrue(manifest["counts"]["val"]["files"] > 0)
        self.assertTrue(manifest["counts"]["test"]["files"] > 0)


def main() -> None:
    """Run this module as an executable."""
    unittest.main(verbosity=1)


if __name__ == "__main__":
    main()
