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

"""Select the smallest relevant PR test targets from changed file paths."""

import argparse
import os
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Iterable, Optional, Sequence


_REPO_TEST_PREFIXES = (
    ".github/workflows/",
    "comm/",
    "configs/",
    "scripts/",
    "tests/",
    "tools/",
)
_REPO_TEST_FILES = {
    "Makefile",
    "pytest.ini",
    "run.py",
}
_SAFE_DUT_COMPONENT = re.compile(r"[A-Za-z0-9_.+-]+\Z")


@dataclass(frozen=True)
class TestTargets:
    """The deterministic test selection exported to the PR workflow."""

    duts: tuple[str, ...]
    run_repo_tests: bool

    @property
    def test_duts(self) -> str:
        return " ".join(self.duts)


def _is_repo_test_path(path: str) -> bool:
    if path in _REPO_TEST_FILES:
        return True
    if path.startswith(_REPO_TEST_PREFIXES):
        return True
    return "/" not in path and path.startswith("requirements") and path.endswith(".txt")


def _dut_target(path: str) -> Optional[str]:
    parts = PurePosixPath(path).parts
    if len(parts) < 2 or not parts[0].startswith("ut_"):
        return None
    root, block = parts[:2]
    if (
        block in {".", ".."}
        or not _SAFE_DUT_COMPONENT.fullmatch(root)
        or not _SAFE_DUT_COMPONENT.fullmatch(block)
    ):
        return None
    return f"{root}/{block}"


def select_test_targets(changed_files: Iterable[str]) -> TestTargets:
    """Classify changed paths without expanding a PR to the all-DUT test suite."""

    duts = set()
    run_repo_tests = False
    for raw_path in changed_files:
        path = raw_path.rstrip("\r\n")
        if not path:
            continue
        target = _dut_target(path)
        if target is not None:
            duts.add(target)
        if _is_repo_test_path(path):
            run_repo_tests = True
    return TestTargets(tuple(sorted(duts)), run_repo_tests)


def write_github_output(output_path: Path, targets: TestTargets) -> None:
    """Append safe, single-line values to the GitHub Actions output file."""

    with output_path.open("a", encoding="utf-8") as output:
        output.write(f"test_duts={targets.test_duts}\n")
        output.write(f"run_repo_tests={'true' if targets.run_repo_tests else 'false'}\n")


def _parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("changed_files", type=Path, help="newline-delimited changed paths")
    parser.add_argument(
        "--github-output",
        type=Path,
        default=os.environ.get("GITHUB_OUTPUT"),
        help="GitHub Actions output file (defaults to GITHUB_OUTPUT)",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _parse_args(argv)
    with args.changed_files.open("r", encoding="utf-8") as changed_files:
        targets = select_test_targets(changed_files)
    if args.github_output is None:
        raise SystemExit("--github-output or GITHUB_OUTPUT is required")
    write_github_output(args.github_output, targets)
    print(f"DUT targets: {targets.test_duts or '(none)'}")
    print(f"Run repository tests: {'yes' if targets.run_repo_tests else 'no'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
