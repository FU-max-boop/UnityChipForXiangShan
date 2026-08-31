import ast
import asyncio
import unittest
from pathlib import Path
from types import SimpleNamespace

from ut_frontend.icache.waylookup.test._test_errors import log_and_reraise


TEST_FILE = (
    Path(__file__).parents[1]
    / "ut_frontend"
    / "icache"
    / "waylookup"
    / "test"
    / "waylookup_test.py"
)
TEST_NAMES = (
    "test_bundle_signal_ranges_and_limits",
    "test_bundle_signal_coverage_complete",
)


def load_waylookup_tests(logs):
    tree = ast.parse(TEST_FILE.read_text())
    functions = []
    for node in tree.body:
        if isinstance(node, ast.AsyncFunctionDef) and node.name in TEST_NAMES:
            node.decorator_list = []
            functions.append(node)

    namespace = {
        "WayLookupEnv": object,
        "log_and_reraise": log_and_reraise,
        "toffee": SimpleNamespace(info=logs.append),
    }
    module = ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[]))
    exec(compile(module, str(TEST_FILE), "exec"), namespace)
    return namespace


class FakeBundle:
    def __init__(self, failure):
        self.failure = failure
        self._stored = 0

    def __getattr__(self, _name):
        return self

    @property
    def value(self):
        if self.failure == "assertion":
            return 7
        return self._stored

    @value.setter
    def value(self, new_value):
        self._stored = new_value & 0x3 if self.failure == "truncate" else new_value

    async def step(self, *_args):
        if self.failure == "runtime":
            raise RuntimeError("synthetic step failure")


class WayLookupExceptionPropagationTest(unittest.TestCase):
    def test_targeted_tests_have_no_broad_exception_handlers(self):
        tree = ast.parse(TEST_FILE.read_text())
        targeted_functions = (
            node
            for node in tree.body
            if isinstance(node, ast.AsyncFunctionDef) and node.name in TEST_NAMES
        )

        broad_handlers = []
        for function in targeted_functions:
            broad_handlers.extend(
                handler
                for handler in ast.walk(function)
                if isinstance(handler, ast.ExceptHandler)
                and isinstance(handler.type, ast.Name)
                and handler.type.id == "Exception"
            )

        self.assertEqual(broad_handlers, [])

    def test_assertion_errors_propagate(self):
        self.assert_failure_propagates("assertion", AssertionError)

    def test_unexpected_runtime_errors_propagate(self):
        self.assert_failure_propagates("runtime", RuntimeError)

    def test_max_value_truncation_remains_allowed(self):
        logs = []
        tests = load_waylookup_tests(logs)
        env = SimpleNamespace(bundle=FakeBundle("truncate"))

        asyncio.run(tests["test_bundle_signal_ranges_and_limits"](env))

        self.assertEqual(logs[-1], "✓ Bundle signal ranges and limits test completed")

    def assert_failure_propagates(self, failure, expected_error):
        for test_name in TEST_NAMES:
            with self.subTest(test_name=test_name):
                logs = []
                tests = load_waylookup_tests(logs)
                env = SimpleNamespace(bundle=FakeBundle(failure))

                with self.assertRaises(expected_error):
                    asyncio.run(tests[test_name](env))

                self.assertTrue(logs)
                self.assertTrue(logs[-1].startswith("✗ "))


if __name__ == "__main__":
    unittest.main()
