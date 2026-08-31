# coding=utf8
# ***************************************************************************************
# This project is licensed under Mulan PSL v2.
# You can use this software according to the terms and conditions of the Mulan PSL v2.
# You may obtain a copy of Mulan PSL v2 at:
#          http://license.coscl.org.cn/MulanPSL2
#
# THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND,
# EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT,
# MERCHANTABILITY OR FIT FOR A PARTICULAR PURPOSE.
#
# See the Mulan PSL v2 for more details.
# **************************************************************************************/

import importlib.util
import logging
import os
import sys
import types
from pathlib import Path

import pytest


def _load_download_rtl_module():
    """Load download_rtl without importing comm's DUT-facing dependencies."""
    package_name = "_download_rtl_test_package"
    functions_name = f"{package_name}.functions"
    module_name = f"{functions_name}.download_rtl"

    package = types.ModuleType(package_name)
    package.__path__ = []
    functions = types.ModuleType(functions_name)
    functions.__path__ = []
    logger = types.ModuleType(f"{package_name}.logger")
    logger.debug = logging.getLogger(__name__).debug
    logger.warning = logging.getLogger(__name__).warning

    source = Path(__file__).parents[1] / "comm" / "functions" / "download_rtl.py"
    spec = importlib.util.spec_from_file_location(module_name, source)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)

    temporary_modules = {
        package_name: package,
        functions_name: functions,
        f"{package_name}.logger": logger,
        module_name: module,
    }
    previous_modules = {
        name: sys.modules.get(name) for name in temporary_modules
    }
    try:
        sys.modules.update(temporary_modules)
        spec.loader.exec_module(module)
    finally:
        for name, previous in previous_modules.items():
            if previous is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = previous
    return module


download_rtl = _load_download_rtl_module()


def _create_extracted_rtl(out_dir: Path, image_name: str = "image") -> Path:
    rtl_dir = out_dir / image_name / "rtl"
    rtl_dir.mkdir(parents=True)
    return rtl_dir


def _assert_current_link(out_dir: Path, expected_target: Path) -> None:
    link = out_dir / "rtl"
    assert link.is_symlink()
    assert os.readlink(link) == str(expected_target)


def test_use_rtl_creates_link_when_none_exists(tmp_path):
    target = _create_extracted_rtl(tmp_path)

    download_rtl.use_rtl("image.tar.gz", str(tmp_path))

    _assert_current_link(tmp_path, target)


def test_use_rtl_replaces_existing_valid_link(tmp_path):
    old_target = _create_extracted_rtl(tmp_path, "old-image")
    new_target = _create_extracted_rtl(tmp_path)
    (tmp_path / "rtl").symlink_to(old_target)

    download_rtl.use_rtl("image.tar.gz", str(tmp_path))

    _assert_current_link(tmp_path, new_target)


def test_use_rtl_replaces_existing_dangling_link(tmp_path):
    dangling_target = tmp_path / "removed-image" / "rtl"
    (tmp_path / "rtl").symlink_to(dangling_target)
    assert not (tmp_path / "rtl").exists()
    new_target = _create_extracted_rtl(tmp_path)

    download_rtl.use_rtl("image.tar.gz", str(tmp_path))

    _assert_current_link(tmp_path, new_target)


def test_use_rtl_does_not_remove_real_rtl_directory(tmp_path):
    real_directory = tmp_path / "rtl"
    marker = real_directory / "keep-me"
    real_directory.mkdir()
    marker.write_text("preserve", encoding="utf-8")
    _create_extracted_rtl(tmp_path)

    with pytest.raises(OSError):
        download_rtl.use_rtl("image.tar.gz", str(tmp_path))

    assert real_directory.is_dir()
    assert marker.read_text(encoding="utf-8") == "preserve"
