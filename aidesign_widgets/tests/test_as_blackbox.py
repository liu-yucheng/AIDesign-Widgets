"""Executable that tests the app as a blackbox."""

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
from os import path as ospath

# Aliases

_copytree = shutil.copytree
_create_subprocess_shell = asyncio.create_subprocess_shell
_dump = json.dump
_exists = ospath.exists
_IO = typing.IO
_isdir = ospath.isdir
_isfile = ospath.isfile
_join = ospath.join
_listdir = os.listdir
_load = json.load
_makedirs = os.makedirs
_Path = pathlib.Path
_PIPE = asyncio.subprocess.PIPE
_remove = os.remove
_re_compile = re.compile
_rmtree = shutil.rmtree
_run = asyncio.run
_TestCase = unittest.TestCase
_Thread = threading.Thread

# End

_timeout = float(30)

_tests_path = str(_Path(__file__).parent)
_repo_path = str(_Path(_tests_path).parent.parent)
_test_data_path = _join(_repo_path, ".aidesign_widgets_test_data")

_default_configs_path = _join(_repo_path, "aidesign_widgets_default_configs")
_default_test_data_path = _join(_default_configs_path, "test_data")

_app_data_path = _join(_repo_path, "aidesign_widgets_app_data")
_grid_crop_config_loc = _join(_app_data_path, "grid_crop_config.json")
_rand_crop_config_loc = _join(_app_data_path, "rand_crop_config.json")
_bulk_crop_config_loc = _join(_app_data_path, "bulk_crop_config.json")
_texture_dataset_config_loc = _join(_app_data_path, "texture_dataset_config.json")

_default_app_data_path = _join(_default_test_data_path, "app_data")
_default_grid_crop_config_loc = _join(_default_app_data_path, "grid_crop_config.json")
_default_rand_crop_config_loc = _join(_default_app_data_path, "rand_crop_config.json")
_default_bulk_crop_config_loc = _join(_default_app_data_path, "bulk_crop_config.json")
_default_texture_dataset_config_loc = _join(_default_app_data_path, "texture_dataset_config.json")

_default_to_crop_path = _join(_default_test_data_path, "to_crop")
_default_to_bulk_crop_path = _join(_default_test_data_path, "to_bulk_crop")

_log_loc = _join(_test_data_path, "log.txt")

_to_crop_path = _join(_test_data_path, "to_crop")
_to_crop_1_loc = _join(_to_crop_path, "to_crop_1.jpg")
_to_bulk_crop_path = _join(_test_data_path, "to_bulk_crop")

_cropped_path = _join(_test_data_path, "cropped")
_bulk_cropped_path = _join(_test_data_path, "bulk_cropped")
_texture_dataset_path = _join(_test_data_path, "texture_dataset")

_grid_crop_config_backup_loc = _join(_test_data_path, "grid_crop_config_backup.json")
_rand_crop_config_backup_loc = _join(_test_data_path, "rand_crop_config_backup.json")
_bulk_crop_config_backup_loc = _join(_test_data_path, "bulk_crop_config_backup.json")
_texture_dataset_config_backup_loc = _join(_test_data_path, "texture_dataset_config_backup.json")


def _fix_newline_format(instr):
    """Fix the newline format."""
    instr = str(instr)

    result = instr
    result = result.replace("\r\n", "\n")
    result = result.replace("\r", "\n")
    return result


async def _async_run_cmd(cmd, instr=""):
    """Async the run command."""
    cmd = str(cmd)
    instr = str(instr)

    subproc = await _create_subprocess_shell(cmd=cmd, stdin=_PIPE, stdout=_PIPE, stderr=_PIPE)
    inbytes = instr.encode("utf-8", "replace")
    out, err = await subproc.communicate(inbytes)
    exit_code = await subproc.wait()

    out = out.decode("utf-8", "replace")
    out = _fix_newline_format(out)
    err = err.decode("utf-8", "replace")
    err = _fix_newline_format(err)
    result = exit_code, out, err
    return result


def _run_cmd(cmd, instr=""):
    """Run the command."""
    cmd = str(cmd)
    instr = str(instr)

    result = _run(_async_run_cmd(cmd, instr))
    return result


class _FuncThread(_Thread):
    """Represent a FuncThread class."""

    def __init__(self, group=None, target=None, name=None, args=(), kwargs={}, *, daemon=None):
        """Initialize the instance with the given arguments.

        Args:
            group: Group.
            target: Target.
            name: Name.
            args: Arguments
            kwargs: Keyword arguments.
            *: Positional-keyword and keyword-only arguments separator.
            daemon: Daemon thread switch.
        """
        super().__init__(group=group, target=target, name=name, args=args, kwargs=kwargs, daemon=daemon)
        self._target = target
        self._args = args
        self._kwargs = kwargs
        self._result = None

    def run(self):
        """Runs the thread."""
        # Adopted from CPython standard library threading source code
        # Ref: https://github.com/python/cpython/blob/main/Lib/threading.py
        try:
            if self._target is not None:
                self._result = self._target(*self._args, **self._kwargs)
        finally:
            # Avoid reference cycles
            del self._target
            del self._args
            del self._kwargs

    def join(self, timeout=None):
        """Joins the thread.

        Args:
            timeout: Timeout length in seconds.

        Returns:
            self._result: Result. Return value.
        """
        super().join(timeout=timeout)
        return self._result


def _load_json(from_loc):
    """Load the json."""
    from_loc = str(from_loc)

    file = open(from_loc, "r")
    result = _load(file)
    file.close()

    result = dict(result)
    return result


def _save_json(from_dict, to_loc):
    """Save the json."""
    from_dict = dict(from_dict)
    to_loc = str(to_loc)

    file = open(to_loc, "w+")
    _dump(from_dict, file, indent=4)
    file.close()


class _TestCmd(_TestCase):
    """Represent a TestCmd class."""

    def __init__(self, methodName=""):
        """Initialize the instance with the given arguments.

        Args:
            methodName: Method name.
        """
        super().__init__(methodName=methodName)
        self._log: _IO = None

    def setUp(self):
        """Sets up before the tests."""
        super().setUp()
        _makedirs(_test_data_path, exist_ok=True)
        self._log = open(_log_loc, "a+")

        start_info = str("\n- Test case {}\n\n").format(type(self).__name__)
        self._log.write(start_info)

    def tearDown(self):
        """Tears down after the tests."""
        super().tearDown()
        end_info = str("\n- End of test case {}\n\n").format(type(self).__name__)
        self._log.write(end_info)

        self._log.flush()
        self._log.close()

    def _logstr(self, str_to_log):
        """Logstr the operation."""
        str_to_log = str(str_to_log)

        if self._log is not None:
            self._log.write(str_to_log)

    def _log_method_start(self, method_name):
        """Log the method start."""
        method_name = str(method_name)

        info = "-- Test method {}\n".format(method_name)
        self._logstr(info)

    def _log_method_end(self, method_name):
        """Log the method end."""
        method_name = str(method_name)

        info = "-- End of test method {}\n".format(method_name)
        self._logstr(info)

    def _log_cmdout_start(self, cmd, stream_name):
        """Log the cmdout start."""
        cmd = str(cmd)
        stream_name = str(stream_name)

        info = '--- "{}" {}\n'.format(cmd, stream_name)
        self._logstr(info)

    def _log_cmdout_end(self, cmd, stream_name):
        """Log the cmdout end."""
        cmd = str(cmd)
        stream_name = str(stream_name)

        info = '--- End of "{}" {}\n'.format(cmd, stream_name)
        self._logstr(info)

    def _log_cmdout(self, cmd, stream_name, out):
        """Log the cmdout."""
        cmd = str(cmd)
        stream_name = str(stream_name)
        out = str(out)

        self._log_cmdout_start(cmd, stream_name)

        out_info = "{}\n".format(out)
        self._logstr(out_info)

        self._log_cmdout_end(cmd, stream_name)

    def _backup_cmd_configs(self):
        """Back up the command configurations."""
        config = _load_json(_grid_crop_config_loc)
        _save_json(config, _grid_crop_config_backup_loc)
        default_config = _load_json(_default_grid_crop_config_loc)
        _save_json(default_config, _grid_crop_config_loc)

        config = _load_json(_rand_crop_config_loc)
        _save_json(config, _rand_crop_config_backup_loc)
        default_config = _load_json(_default_rand_crop_config_loc)
        _save_json(default_config, _rand_crop_config_loc)

        config = _load_json(_bulk_crop_config_loc)
        _save_json(config, _bulk_crop_config_backup_loc)
        default_config = _load_json(_default_bulk_crop_config_loc)
        _save_json(default_config, _bulk_crop_config_loc)

        if _exists(_texture_dataset_config_loc):
            config = _load_json(_texture_dataset_config_loc)
            _save_json(config, _texture_dataset_config_backup_loc)
        default_config = _load_json(_default_texture_dataset_config_loc)
        _save_json(default_config, _texture_dataset_config_loc)

    def _restore_cmd_configs(self):
        """Restore the command configurations."""
        config_backup = _load_json(_grid_crop_config_backup_loc)
        _save_json(config_backup, _grid_crop_config_loc)

        if _exists(_grid_crop_config_backup_loc):
            _remove(_grid_crop_config_backup_loc)

        config_backup = _load_json(_rand_crop_config_backup_loc)
        _save_json(config_backup, _rand_crop_config_loc)

        if _exists(_rand_crop_config_backup_loc):
            _remove(_rand_crop_config_backup_loc)

        config_backup = _load_json(_bulk_crop_config_backup_loc)
        _save_json(config_backup, _bulk_crop_config_loc)

        if _exists(_bulk_crop_config_backup_loc):
            _remove(_bulk_crop_config_backup_loc)

        if _exists(_texture_dataset_config_backup_loc):
            config_backup = _load_json(_texture_dataset_config_backup_loc)
            _save_json(config_backup, _texture_dataset_config_loc)
            _remove(_texture_dataset_config_backup_loc)
        elif _exists(_texture_dataset_config_loc):
            _remove(_texture_dataset_config_loc)


class _TestSimpleCmd(_TestCmd):
    """Represent a TestSimpleCmd class."""

    def _test_cmd_norm(self, cmd, instr=""):
        """Test the command normalize."""
        cmd = str(cmd)
        instr = str(instr)

        thread = _FuncThread(target=_run_cmd, args=[cmd, instr])
        thread.start()
        exit_code, out, err = thread.join(_timeout)
        timed_out = thread.is_alive()

        self._log_cmdout(cmd, "stdout", out)
        self._log_cmdout(cmd, "stderr", err)

        fail_msg = 'Running "{}" results in a timeout'.format(cmd)
        self.assertTrue(timed_out is False, fail_msg)

        fail_msg = 'Running "{}" results in an unexpected exit code: {}'.format(cmd, exit_code)
        self.assertTrue(exit_code == 0, fail_msg)


class TestWidgets(_TestSimpleCmd):
    """Tests for the "widgets" command."""

    def test_norm(self):
        """Tests the normal use case."""
        method_name = self.test_norm.__name__
        cmd = "widgets"
        instr = ""
        self._log_method_start(method_name)
        self._test_cmd_norm(cmd, instr)
        self._log_method_end(method_name)


class TestWidgetsHelp(_TestSimpleCmd):
    """Tests for the "widgets help" command."""

    def test_norm(self):
        """Tests the normal use case."""
        method_name = self.test_norm.__name__
        cmd = "widgets help"
        instr = ""
        self._log_method_start(method_name)
        self._test_cmd_norm(cmd, instr)
        self._log_method_end(method_name)


class TestWidgetsPathName(_TestSimpleCmd):
    """Tests for the "widgets path-name" command."""

    def test_norm(self):
        """Tests the normal use case."""
        method_name = self.test_norm.__name__
        cmd = f"widgets path-name {_repo_path}"
        instr = ""
        self._log_method_start(method_name)
        self._test_cmd_norm(cmd, instr)
        self._log_method_end(method_name)


class TestWidgetsInfo(_TestSimpleCmd):
    """Tests for the "widgets info" command."""

    def test_norm(self):
        """Tests the normal use case."""
        method_name = self.test_norm.__name__
        cmd = "widgets info"
        instr = ""
        self._log_method_start(method_name)
        self._test_cmd_norm(cmd, instr)
        self._log_method_end(method_name)


class TestWidgetsGridCrop(_TestCmd):
    """Tests for the "widgets grid-crop" command."""

    def setUp(self):
        """Sets up before the tests."""
        super().setUp()
        self._backup_cmd_configs()

        _rmtree(_cropped_path, ignore_errors=True)
        _rmtree(_to_crop_path, ignore_errors=True)
        _makedirs(_cropped_path, exist_ok=True)
        _copytree(_default_to_crop_path, _to_crop_path)

        config = _load_json(_grid_crop_config_loc)
        config["image_location"] = _to_crop_1_loc
        config["output_path"] = _cropped_path
        _save_json(config, _grid_crop_config_loc)

    def tearDown(self):
        """Tears down after the tests."""
        super().tearDown()
        self._restore_cmd_configs()

        _rmtree(_cropped_path, ignore_errors=True)
        _rmtree(_to_crop_path, ignore_errors=True)

    def test_norm(self):
        """Tests the normal use case."""
        method_name = self.test_norm.__name__
        self._log_method_start(method_name)

        cmd = "widgets grid-crop"
        instr = "\n"
        thread = _FuncThread(target=_run_cmd, args=[cmd, instr])
        thread.start()
        exit_code, out, err = thread.join(_timeout)
        timed_out = thread.is_alive()

        self._log_cmdout(cmd, "stdout", out)
        self._log_cmdout(cmd, "stderr", err)

        fail_msg = 'Running "{}" results in a timeout'.format(cmd)
        self.assertTrue(timed_out is False, fail_msg)

        fail_msg = 'Running "{}" results in an unexpected exit code: {}'.format(cmd, exit_code)
        self.assertTrue(exit_code == 0, fail_msg)

        format_incorrect_info = "results format incorrect"

        isdir = _isdir(_cropped_path)
        fail_msg = "{} is not a directory; {}".format(_cropped_path, format_incorrect_info)
        self.assertTrue(isdir, fail_msg)

        regexs = [_re_compile(r".*-At-.*-Crop-.*(-Resize-.*)?(-Flip-(x|y|xy))?(-Rotation-(x|y|xy))?-Time-.*\.jpg")]
        names = _listdir(_cropped_path)

        for name in names:
            obj_path = _join(_cropped_path, name)
            isfile = _isfile(obj_path)
            fail_msg = "The object at path {} is not a file; {}".format(obj_path, format_incorrect_info)
            self.assertTrue(isfile, fail_msg)

            for regex in regexs:
                matched = bool(regex.match(name))

                fail_msg = "File name {} in {} does not match pattern {}; {}".format(
                    name, _cropped_path, str(regex), format_incorrect_info
                )

                self.assertTrue(matched, fail_msg)
            # end for
        # end for

        self._log_method_end(method_name)


class TestWidgetsRandCrop(_TestCmd):
    """Tests for the "widgets rand-crop" command."""

    def setUp(self):
        """Sets up before the tests."""
        super().setUp()
        self._backup_cmd_configs()

        _rmtree(_cropped_path, ignore_errors=True)
        _rmtree(_to_crop_path, ignore_errors=True)
        _makedirs(_cropped_path, exist_ok=True)
        _copytree(_default_to_crop_path, _to_crop_path)

        config = _load_json(_rand_crop_config_loc)
        config["image_location"] = _to_crop_1_loc
        config["output_path"] = _cropped_path
        _save_json(config, _rand_crop_config_loc)

    def tearDown(self):
        """Tears down after the tests."""
        super().tearDown()
        self._restore_cmd_configs()

        _rmtree(_cropped_path, ignore_errors=True)
        _rmtree(_to_crop_path, ignore_errors=True)

    def test_norm(self):
        """Tests the normal use case."""
        method_name = self.test_norm.__name__
        self._log_method_start(method_name)

        cmd = "widgets rand-crop"
        instr = "\n"
        thread = _FuncThread(target=_run_cmd, args=[cmd, instr])
        thread.start()
        exit_code, out, err = thread.join(_timeout)
        timed_out = thread.is_alive()

        self._log_cmdout(cmd, "stdout", out)
        self._log_cmdout(cmd, "stderr", err)

        fail_msg = 'Running "{}" results in a timeout'.format(cmd)
        self.assertTrue(timed_out is False, fail_msg)

        fail_msg = 'Running "{}" results in an unexpected exit code: {}'.format(cmd, exit_code)
        self.assertTrue(exit_code == 0, fail_msg)

        format_incorrect_info = "results format incorrect"

        isdir = _isdir(_cropped_path)
        fail_msg = "{} is not a directory; {}".format(_cropped_path, format_incorrect_info)
        self.assertTrue(isdir, fail_msg)

        regexs = [_re_compile(r".*-At-.*-Crop-.*(-Resize-.*)?(-Flip-(x|y|xy))?(-Rotation-(x|y|xy))?-Time-.*\.jpg")]
        names = _listdir(_cropped_path)

        for name in names:
            obj_path = _join(_cropped_path, name)
            isfile = _isfile(obj_path)
            fail_msg = "The object at path {} is not a file; {}".format(obj_path, format_incorrect_info)
            self.assertTrue(isfile, fail_msg)

            for regex in regexs:
                matched = bool(regex.match(name))

                fail_msg = "File name {} in {} does not match pattern {}; {}".format(
                    name, _cropped_path, str(regex), format_incorrect_info
                )

                self.assertTrue(matched, fail_msg)
            # end for
        # end for

        self._log_method_end(method_name)


class TestWidgetsBulkCrop(_TestCmd):
    """Tests for the "widgets bulk-crop <command> ..." command."""

    def setUp(self):
        """Sets up before the tests."""
        super().setUp()
        self._backup_cmd_configs()

        _rmtree(_bulk_cropped_path, ignore_errors=True)
        _rmtree(_to_bulk_crop_path, ignore_errors=True)
        _makedirs(_bulk_cropped_path, exist_ok=True)
        _copytree(_default_to_bulk_crop_path, _to_bulk_crop_path)

        config = _load_json(_bulk_crop_config_loc)
        config["bulk_input_path"] = _to_bulk_crop_path
        config["bulk_output_path"] = _bulk_cropped_path
        _save_json(config, _bulk_crop_config_loc)

    def tearDown(self):
        """Tears down after the tests."""
        super().tearDown()
        self._restore_cmd_configs()

        _rmtree(_bulk_cropped_path, ignore_errors=True)
        _rmtree(_to_bulk_crop_path, ignore_errors=True)

    def test_norm_grid(self):
        """Tests the normal use case for the "grid" subcommand."""
        method_name = self.test_norm_grid.__name__
        self._log_method_start(method_name)

        cmd = "widgets bulk-crop grid"
        instr = "\n"
        thread = _FuncThread(target=_run_cmd, args=[cmd, instr])
        thread.start()
        exit_code, out, err = thread.join(_timeout)
        timed_out = thread.is_alive()

        self._log_cmdout(cmd, "stdout", out)
        self._log_cmdout(cmd, "stderr", err)

        fail_msg = 'Running "{}" results in a timeout'.format(cmd)
        self.assertTrue(timed_out is False, fail_msg)

        fail_msg = 'Running "{}" results in an unexpected exit code: {}'.format(cmd, exit_code)
        self.assertTrue(exit_code == 0, fail_msg)

        format_incorrect_info = "results format incorrect"

        isdir = _isdir(_bulk_cropped_path)
        fail_msg = "{} is not a directory; {}".format(_bulk_cropped_path, format_incorrect_info)
        self.assertTrue(isdir, fail_msg)

        regexs_depth_1 = [_re_compile(r"GridCrop-.*")]
        regexs_depth_2 = [
            _re_compile(r".*-At-.*-Crop-.*(-Resize-.*)?(-Flip-(x|y|xy))?(-Rotation-(x|y|xy))?-Time-.*\.jpg")
        ]

        names_depth_1 = _listdir(_bulk_cropped_path)

        for name_depth_1 in names_depth_1:
            obj_path_depth_1 = _join(_bulk_cropped_path, name_depth_1)
            isdir_depth_1 = _isdir(obj_path_depth_1)
            fail_msg = "The object at path {} is not a directory; {}".format(obj_path_depth_1, format_incorrect_info)
            self.assertTrue(isdir_depth_1, fail_msg)

            for regex_depth_1 in regexs_depth_1:
                matched = bool(regex_depth_1.match(name_depth_1))

                fail_msg = "Folder name {} in {} does not match pattern {}; {}".format(
                    name_depth_1, _bulk_cropped_path, str(regex_depth_1), format_incorrect_info
                )

                self.assertTrue(matched, fail_msg)
            # end for

            names_depth_2 = _listdir(obj_path_depth_1)

            for name_depth_2 in names_depth_2:
                obj_path_depth_2 = _join(_bulk_cropped_path, name_depth_1, name_depth_2)
                isfile_depth_2 = _isfile(obj_path_depth_2)
                fail_msg = "The object at path {} is not a file; {}".format(obj_path_depth_2, format_incorrect_info)
                self.assertTrue(isfile_depth_2, fail_msg)

                for regex_depth_2 in regexs_depth_2:
                    matched = bool(regex_depth_2.match(name_depth_2))

                    fail_msg = "File name {} in {} does not match pattern {}; {}".format(
                        name_depth_2, obj_path_depth_1, str(regex_depth_2), format_incorrect_info
                    )

                    self.assertTrue(matched, fail_msg)
                # end for
            # end for
        # end for

        self._log_method_end(method_name)

    def test_norm_rand(self):
        """Tests the normal use case for the "rand" subcommand."""
        method_name = self.test_norm_grid.__name__
        self._log_method_start(method_name)

        cmd = "widgets bulk-crop rand"
        instr = "\n"
        thread = _FuncThread(target=_run_cmd, args=[cmd, instr])
        thread.start()
        exit_code, out, err = thread.join(_timeout)
        timed_out = thread.is_alive()

        self._log_cmdout(cmd, "stdout", out)
        self._log_cmdout(cmd, "stderr", err)

        fail_msg = 'Running "{}" results in a timeout'.format(cmd)
        self.assertTrue(timed_out is False, fail_msg)

        fail_msg = 'Running "{}" results in an unexpected exit code: {}'.format(cmd, exit_code)
        self.assertTrue(exit_code == 0, fail_msg)

        format_incorrect_info = "results format incorrect"

        isdir = _isdir(_bulk_cropped_path)
        fail_msg = "{} is not a directory; {}".format(_bulk_cropped_path, format_incorrect_info)
        self.assertTrue(isdir, fail_msg)

        regexs_depth_1 = [_re_compile(r"RandCrop-.*")]
        regexs_depth_2 = [
            _re_compile(r".*-At-.*-Crop-.*(-Resize-.*)?(-Flip-(x|y|xy))?(-Rotation-(x|y|xy))?-Time-.*\.jpg")
        ]

        names_depth_1 = _listdir(_bulk_cropped_path)

        for name_depth_1 in names_depth_1:
            obj_path_depth_1 = _join(_bulk_cropped_path, name_depth_1)
            isdir_depth_1 = _isdir(obj_path_depth_1)
            fail_msg = "The object at path {} is not a directory; {}".format(obj_path_depth_1, format_incorrect_info)
            self.assertTrue(isdir_depth_1, fail_msg)

            for regex_depth_1 in regexs_depth_1:
                matched = bool(regex_depth_1.match(name_depth_1))

                fail_msg = "Folder name {} in {} does not match pattern {}; {}".format(
                    name_depth_1, _bulk_cropped_path, str(regex_depth_1), format_incorrect_info
                )

                self.assertTrue(matched, fail_msg)
            # end for

            names_depth_2 = _listdir(obj_path_depth_1)

            for name_depth_2 in names_depth_2:
                obj_path_depth_2 = _join(_bulk_cropped_path, name_depth_1, name_depth_2)
                isfile_depth_2 = _isfile(obj_path_depth_2)
                fail_msg = "The object at path {} is not a file; {}".format(obj_path_depth_2, format_incorrect_info)
                self.assertTrue(isfile_depth_2, fail_msg)

                for regex_depth_2 in regexs_depth_2:
                    matched = bool(regex_depth_2.match(name_depth_2))

                    fail_msg = "File name {} in {} does not match pattern {}; {}".format(
                        name_depth_2, obj_path_depth_1, str(regex_depth_2), format_incorrect_info
                    )

                    self.assertTrue(matched, fail_msg)
                # end for
            # end for
        # end for

        self._log_method_end(method_name)


class TestWidgetsTextureDataset(_TestCmd):
    """Tests for the "widgets texture-dataset" command."""

    def setUp(self):
        """Sets up before the tests."""
        super().setUp()
        self._backup_cmd_configs()

        _rmtree(_texture_dataset_path, ignore_errors=True)
        _rmtree(_to_crop_path, ignore_errors=True)
        _copytree(_default_to_crop_path, _to_crop_path)

        config = _load_json(_texture_dataset_config_loc)
        config["input_folder"] = _to_crop_path
        config["output_folder"] = _texture_dataset_path
        _save_json(config, _texture_dataset_config_loc)

    def tearDown(self):
        """Tears down after the tests."""
        super().tearDown()
        self._restore_cmd_configs()

        _rmtree(_texture_dataset_path, ignore_errors=True)
        _rmtree(_to_crop_path, ignore_errors=True)

    def test_norm(self):
        """Tests the normal use case."""
        method_name = self.test_norm.__name__
        self._log_method_start(method_name)

        cmd = "widgets texture-dataset"
        instr = "\n"
        thread = _FuncThread(target=_run_cmd, args=[cmd, instr])
        thread.start()
        exit_code, out, err = thread.join(_timeout)
        timed_out = thread.is_alive()

        self._log_cmdout(cmd, "stdout", out)
        self._log_cmdout(cmd, "stderr", err)

        fail_msg = 'Running "{}" results in a timeout'.format(cmd)
        self.assertTrue(timed_out is False, fail_msg)

        fail_msg = 'Running "{}" results in an unexpected exit code: {}'.format(cmd, exit_code)
        self.assertTrue(exit_code == 0, fail_msg)

        format_incorrect_info = "results format incorrect"

        train_path = _join(_texture_dataset_path, "train", "texture")
        val_path = _join(_texture_dataset_path, "val", "texture")
        test_path = _join(_texture_dataset_path, "test", "texture")
        previews_path = _join(_texture_dataset_path, "previews")
        manifest_path = _join(_texture_dataset_path, "manifest.json")

        for directory in [train_path, val_path, test_path, previews_path]:
            isdir = _isdir(directory)
            fail_msg = "{} is not a directory; {}".format(directory, format_incorrect_info)
            self.assertTrue(isdir, fail_msg)

        train_regex = _re_compile(r".*_s(2|4)_b\d{2}_\d{3}_a[0-7]\.png")
        held_out_regex = _re_compile(r".*_s(2|4)_b\d{2}_\d{3}\.png")

        for directory, regex in [(train_path, train_regex), (val_path, held_out_regex), (test_path, held_out_regex)]:
            names = _listdir(directory)
            fail_msg = "No generated files found in {}".format(directory)
            self.assertTrue(len(names) > 0, fail_msg)
            for name in names:
                matched = bool(regex.match(name))
                fail_msg = "File name {} in {} does not match pattern {}; {}".format(
                    name, directory, str(regex), format_incorrect_info
                )
                self.assertTrue(matched, fail_msg)

        for preview_name in ["train_preview.png", "val_preview.png", "test_preview.png"]:
            preview_location = _join(previews_path, preview_name)
            fail_msg = "{} does not exist; {}".format(preview_location, format_incorrect_info)
            self.assertTrue(_isfile(preview_location), fail_msg)

        manifest_file = open(manifest_path, "r", encoding="utf-8")
        manifest = _load(manifest_file)
        manifest_file.close()
        self.assertEqual(manifest["random_seed"], 20261222)
        self.assertEqual(manifest["fragment_resolution"], 16)
        self.assertTrue(manifest["counts"]["train"]["files"] > 0)
        self.assertTrue(manifest["counts"]["val"]["files"] > 0)
        self.assertTrue(manifest["counts"]["test"]["files"] > 0)

        self._log_method_end(method_name)


def main():
    """Runs this module as an executable."""
    unittest.main(verbosity=1)


if __name__ == "__main__":
    main()
