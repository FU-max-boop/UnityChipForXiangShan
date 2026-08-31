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
# ***************************************************************************************/

from pathlib import Path

import pytest

from comm import init_cfg


ROOT_DIR = Path(__file__).resolve().parents[1]


def test_init_cfg_merges_ci_config_with_nested_defaults():
    cfg_file = ROOT_DIR / "configs/ci.yaml"

    cfg = init_cfg(cfg_file)

    assert cfg.load_path == str(cfg_file)
    assert cfg.test.skip_tags == ["RARELY_USED"]
    assert cfg.test.run_tags == []
    assert cfg.test.skip_cases == []
    assert cfg.test.run_cases == []
    assert cfg.test.skip_exceptions == []
    assert cfg.report.report_dir == "report"
    assert cfg.report.information.title == "XiangShan KMH CI Test"
    assert cfg.report.information.user.name == "ci-bot"
    assert cfg.report.information.user.email == "ci-bot@no-replay.com"
    assert cfg.report.information.meta.version


def test_init_cfg_merges_noskip_config_with_nested_defaults():
    cfg_file = ROOT_DIR / "configs/noskip.yaml"

    cfg = init_cfg(cfg_file)

    assert cfg.load_path == str(cfg_file)
    assert cfg.test.skip_tags == []
    assert cfg.test.run_tags == []
    assert cfg.test.skip_cases == []
    assert cfg.test.run_cases == []
    assert cfg.test.skip_exceptions == []


@pytest.mark.parametrize("content", ["", "null\n", "false\n", "[]\n"])
def test_init_cfg_rejects_non_mapping_yaml_root(tmp_path, content):
    cfg_file = tmp_path / "invalid.yaml"
    cfg_file.write_text(content, encoding="utf-8")

    with pytest.raises(TypeError, match=r"must contain a YAML mapping"):
        init_cfg(cfg_file)
