import importlib.util
import sys
import types
from pathlib import Path

import pytest


@pytest.fixture
def result_module(monkeypatch):
    """Load comm.result without importing the hardware-facing comm package."""
    repo_root = Path(__file__).resolve().parents[1]
    package = types.ModuleType("comm")
    package.__path__ = [str(repo_root / "comm")]
    logger = types.ModuleType("comm.logger")
    logger.warnings = []
    logger.warning = logger.warnings.append

    monkeypatch.setitem(sys.modules, "comm", package)
    monkeypatch.setitem(sys.modules, "comm.logger", logger)
    spec = importlib.util.spec_from_file_location(
        "comm.result", repo_root / "comm" / "result.py"
    )
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    module.test_warnings = logger.warnings
    return module


def _coverage_html(covered, total):
    return "\n".join(
        [
            '<td class="headerItem">Lines:</td>',
            f'<td class="headerCovTableEntry">{covered}</td>',
            f'<td class="headerCovTableEntry">{total}</td>',
        ]
    )


def _search(result_module, target_dir, selectors):
    path = "/dut/unit"
    extend_info = {
        path: {
            "target_line_coverage_files": [],
            "matched_line_coverage_files": [],
        }
    }
    counts = result_module.search_line_coverage(
        selectors, str(target_dir), path, extend_info
    )
    return counts, extend_info[path]


@pytest.mark.parametrize(
    "selectors", [("alpha.v", "beta.v"), ("beta.v", "alpha.v")]
)
def test_multiple_files_are_aggregated_independent_of_selector_order(
    result_module, tmp_path, selectors
):
    (tmp_path / "alpha.v.gcov.html").write_text(_coverage_html(3, 10))
    (tmp_path / "beta.v.gcov.html").write_text(_coverage_html(7, 20))

    counts, details = _search(result_module, tmp_path, selectors)

    assert counts == (10, 30)
    matched_counts = sorted(
        (covered, total)
        for _, covered, total in details["matched_line_coverage_files"]
    )
    assert matched_counts == [
        (3, 10),
        (7, 20),
    ]


@pytest.mark.parametrize(
    "malformed_html",
    [
        "not a coverage summary",
        "\n".join(
            [
                '<td class="headerItem">Lines:</td>',
                '<td class="headerCovTableEntry">99</td>',
            ]
        ),
    ],
)
def test_malformed_file_is_reported_without_erasing_valid_counts(
    result_module, tmp_path, malformed_html
):
    (tmp_path / "valid.v.gcov.html").write_text(_coverage_html(3, 10))
    (tmp_path / "bad.v.gcov.html").write_text(malformed_html)

    counts, details = _search(result_module, tmp_path, ("valid.v", "bad.v"))

    assert counts == (3, 10)
    assert details["matched_line_coverage_files"][-1][1:] == (0, 0)
    assert len(result_module.test_warnings) == 1
    assert "Failed to get line coverage" in result_module.test_warnings[0]


def test_duplicate_selectors_count_each_report_once(result_module, tmp_path):
    (tmp_path / "unit.v.gcov.html").write_text(_coverage_html(3, 10))

    counts, details = _search(result_module, tmp_path, ("unit.v", "unit.v"))

    assert counts == (3, 10)
    assert len(details["matched_line_coverage_files"]) == 1
