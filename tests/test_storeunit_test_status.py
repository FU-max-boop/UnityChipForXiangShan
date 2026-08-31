import ast
import unittest
from collections import Counter
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
STOREUNIT_TEST_FILE = (
    REPO_ROOT / "ut_mem_block" / "lsu" / "storeunit" / "test_storeunit.py"
)
EXPECTED_TEST_NAMES = {
    "test_scalar_dispatch",
    "test_vector_dispatch",
    "test_s0_address_calc",
    "test_s1_raw_check",
    "test_s2_sq_mark_ready",
    "test_split",
    "test_offset",
    "test_tlb_miss",
    "test_violation",
    "test_recovery_mech",
    "test_write_merge",
    "test_plru_replace",
    "test_order",
    "test_mmio_exception",
    "test_exec",
    "test_forward",
    "test_scalar_split",
    "test_misaligned_exception",
}


def _test_functions(tree):
    return [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name.startswith("test_")
    ]


def _is_placeholder(test_function):
    body = test_function.body
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]
    return not body or all(isinstance(statement, ast.Pass) for statement in body)


def _has_placeholder_skip(test_function):
    for decorator in test_function.decorator_list:
        if not isinstance(decorator, ast.Call):
            continue
        marker = decorator.func
        if not isinstance(marker, ast.Attribute) or marker.attr != "skip":
            continue
        pytest_mark = marker.value
        if (
            isinstance(pytest_mark, ast.Attribute)
            and pytest_mark.attr == "mark"
            and isinstance(pytest_mark.value, ast.Name)
            and pytest_mark.value.id == "pytest"
        ):
            return any(
                keyword.arg == "reason"
                and isinstance(keyword.value, ast.Name)
                and keyword.value.id == "_PLACEHOLDER_REASON"
                for keyword in decorator.keywords
            )
    return False


class TestStoreUnitTestStatus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = STOREUNIT_TEST_FILE.read_text(encoding="utf-8")
        cls.test_functions = _test_functions(ast.parse(source))

    def test_all_published_test_points_have_unique_collectable_names(self):
        names = [test_function.name for test_function in self.test_functions]
        duplicate_names = sorted(
            name for name, count in Counter(names).items() if count > 1
        )

        self.assertEqual(
            duplicate_names,
            [],
            "duplicate module-level test names are overwritten before pytest collection",
        )
        self.assertEqual(set(names), EXPECTED_TEST_NAMES)
        self.assertEqual(len(names), len(EXPECTED_TEST_NAMES))

    def test_placeholder_marker_matches_placeholder_body(self):
        mismatched_status = [
            test_function.name
            for test_function in self.test_functions
            if _is_placeholder(test_function)
            != _has_placeholder_skip(test_function)
        ]

        self.assertEqual(
            mismatched_status,
            [],
            "placeholder tests must be skipped, and implemented tests must run",
        )


if __name__ == "__main__":
    unittest.main()
