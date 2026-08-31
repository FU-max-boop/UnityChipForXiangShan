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
# See the Mulan PSL v2 for more details.
# **************************************************************************************/


from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from comm.cfg.model import UnityChipConfig
from comm.functions.cfg import init_cfg


DEFAULT_CONFIG = Path(__file__).parents[1] / "configs" / "_default.yaml"


def load_config_with_line_grate(key=None, value=None):
    with DEFAULT_CONFIG.open(encoding="utf-8") as config_file:
        config_data = yaml.safe_load(config_file)

    if key is not None:
        information = config_data["report"]["information"]
        information.pop("line_grate", None)
        information[key] = value

    return UnityChipConfig.model_validate(config_data)


def dumped_report_information(config):
    return config.model_dump(mode="json", by_alias=True)["report"]["information"]


def test_default_line_grate_is_loaded_and_serialized_for_reporter():
    config = load_config_with_line_grate()

    assert config.report.information.line_grate == 99
    assert dumped_report_information(config)["line_grate"] == 99
    assert "line_greate" not in dumped_report_information(config)


def test_missing_line_grate_uses_reporter_default():
    with DEFAULT_CONFIG.open(encoding="utf-8") as config_file:
        config_data = yaml.safe_load(config_file)
    config_data["report"]["information"].pop("line_grate")

    config = UnityChipConfig.model_validate(config_data)

    assert config.report.information.line_grate == 99
    assert dumped_report_information(config)["line_grate"] == 99


@pytest.mark.parametrize("line_grate", [1, 73, 100])
def test_custom_line_grate_round_trips(line_grate):
    config = load_config_with_line_grate("line_grate", line_grate)

    assert config.report.information.line_grate == line_grate
    assert dumped_report_information(config)["line_grate"] == line_grate


def test_legacy_line_greate_input_is_normalized_to_reporter_key():
    config = load_config_with_line_grate("line_greate", 73)

    assert config.report.information.line_grate == 73
    assert dumped_report_information(config)["line_grate"] == 73
    assert "line_greate" not in dumped_report_information(config)


@pytest.mark.parametrize("attribute", ["line_grate", "line_greate"])
def test_runtime_assignment_is_validated_and_normalized(attribute):
    config = load_config_with_line_grate()

    setattr(config.report.information, attribute, 73)

    assert config.report.information.line_grate == 73
    assert config.report.information.line_greate == 73
    assert dumped_report_information(config)["line_grate"] == 73


@pytest.mark.parametrize("attribute", ["line_grate", "line_greate"])
@pytest.mark.parametrize("invalid_value", [0, 101])
def test_runtime_assignment_rejects_invalid_percentage(attribute, invalid_value):
    config = load_config_with_line_grate()

    with pytest.raises(ValidationError):
        setattr(config.report.information, attribute, invalid_value)

    assert config.report.information.line_grate == 99


@pytest.mark.parametrize("key", ["line_grate", "line_greate"])
def test_init_cfg_key_value_override_uses_validated_compatibility_path(key):
    config = init_cfg(args=[f"report.information.{key}=73"])

    assert config.report.information.line_grate == 73
    assert dumped_report_information(config)["line_grate"] == 73


@pytest.mark.parametrize("key", ["line_grate", "line_greate"])
def test_init_cfg_key_value_override_rejects_invalid_percentage(key):
    with pytest.raises(ValidationError):
        init_cfg(args=[f"report.information.{key}=0"])


def test_canonical_line_grate_wins_when_both_spellings_are_present():
    with DEFAULT_CONFIG.open(encoding="utf-8") as config_file:
        config_data = yaml.safe_load(config_file)
    config_data["report"]["information"]["line_grate"] = 88
    config_data["report"]["information"]["line_greate"] = 77

    config = UnityChipConfig.model_validate(config_data)

    assert config.report.information.line_grate == 88
    assert dumped_report_information(config)["line_grate"] == 88


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("line_grate", -1),
        ("line_grate", 0),
        ("line_grate", 101),
        ("line_greate", -1),
        ("line_greate", 0),
        ("line_greate", 101),
    ],
)
def test_line_grate_rejects_values_outside_percentage_bounds(key, value):
    with pytest.raises(ValidationError):
        load_config_with_line_grate(key, value)
