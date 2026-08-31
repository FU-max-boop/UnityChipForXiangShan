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

from pathlib import Path

import yaml

from tools.ci.select_test_targets import select_test_targets, write_github_output


_WORKFLOW_PATH = (
    Path(__file__).parents[1]
    / ".github"
    / "workflows"
    / "self-hosted-ci-pr-checker.yaml"
)


def test_only_ut_changes_select_sorted_unique_dut_targets():
    targets = select_test_targets([
        "ut_frontend/ftq/test_ftq.py\n",
        "ut_backend/ctrl_block/rob/test_rob.py\n",
        "ut_frontend/ftq/env.py\n",
    ])

    assert targets.duts == ("ut_backend/ctrl_block", "ut_frontend/ftq")
    assert targets.test_duts == "ut_backend/ctrl_block ut_frontend/ftq"
    assert targets.run_repo_tests is False


def test_only_repo_changes_run_repository_tests_without_duts():
    for path in (
        "comm/functions/cfg.py",
        "configs/ci.yaml",
        "scripts/build_ut_frontend_bpu_ittage.py",
        "tests/test_cfg.py",
        "tools/insn_gen.py",
        "run.py",
        "Makefile",
        "pytest.ini",
        "requirements.txt",
        "requirements-dev.txt",
        ".github/workflows/self-hosted-ci-pr-checker.yaml",
        ".github/workflows/self-hosted-ci-test-report.yaml",
    ):
        targets = select_test_targets([path])
        assert targets.duts == ()
        assert targets.run_repo_tests is True, path


def test_mixed_changes_select_both_test_categories():
    targets = select_test_targets([
        "comm/result.py",
        "ut_mem_block/lsu/storeunit/test_storeunit.py",
    ])

    assert targets.duts == ("ut_mem_block/lsu",)
    assert targets.run_repo_tests is True


def test_documentation_only_changes_select_no_tests():
    targets = select_test_targets([
        "README.md",
        "documents/content/en/guide.md",
        "LICENSE",
    ])

    assert targets.duts == ()
    assert targets.run_repo_tests is False


def test_no_rename_diff_paths_cover_deleted_and_added_files():
    targets = select_test_targets([
        "ut_frontend/ifu/old_test.py",  # deleted side of a rename
        "tests/test_ifu_helpers.py",  # added side of a rename
        "ut_misc/mmio/removed_test.py",  # deleted file
    ])

    assert targets.duts == ("ut_frontend/ifu", "ut_misc/mmio")
    assert targets.run_repo_tests is True


def test_unsafe_or_incomplete_ut_paths_are_not_exported():
    targets = select_test_targets([
        "ut_frontend",
        "ut_frontend/../run.py",
        "ut_frontend/$(touch injected)/test.py",
        "ut_frontend/ifu;echo-injected/test.py",
    ])

    assert targets.duts == ()
    assert targets.run_repo_tests is False


def test_writes_github_output_in_stable_single_line_format(tmp_path):
    output_path = tmp_path / "github-output"
    targets = select_test_targets([
        "tests/test_cfg.py",
        "ut_frontend/ftq/test_ftq.py",
        "ut_backend/ctrl_block/rob/test_rob.py",
    ])

    write_github_output(output_path, targets)

    assert output_path.read_text(encoding="utf-8") == (
        "test_duts=ut_backend/ctrl_block ut_frontend/ftq\n"
        "run_repo_tests=true\n"
    )


def test_repo_workflow_runs_pytest_directly_and_preserves_its_exit_status():
    workflow = yaml.safe_load(_WORKFLOW_PATH.read_text(encoding="utf-8"))
    steps = workflow["jobs"]["pr_run_tests"]["steps"]
    repo_step = next(step for step in steps if step["name"] == "Run repository tests")
    dut_step = next(
        step for step in steps
        if step["name"] == "Run tests in the changed ut_* directories"
    )

    assert repo_step["run"].strip() == "python3 -m pytest -vs tests"
    assert "make test" in dut_step["run"]
