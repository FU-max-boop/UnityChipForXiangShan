import asyncio
import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


ENV_PATH = (
    Path(__file__).parents[1]
    / "ut_frontend"
    / "bpu"
    / "tagesc"
    / "env"
    / "tage_sc_env.py"
)


def _module(name, **members):
    module = types.ModuleType(name)
    for member_name, value in members.items():
        setattr(module, member_name, value)
    return module


async def _clock_cycles(item, ncycles=1):
    for _ in range(ncycles):
        await item.event.wait()


async def _value(item, value, delay=1):
    for _ in range(delay):
        await item.event.wait()
    while item.value != value:
        await item.event.wait()


def _load_env_module():
    stubs = {
        "toffee": _module(
            "toffee", Env=object, ClockCycles=_clock_cycles, Value=_value
        ),
        "dut.Tage_SC": _module("dut.Tage_SC", DUTTage_SC=object),
        "ut_frontend.bpu.tagesc.agent": _module(
            "ut_frontend.bpu.tagesc.agent", PredictAgent=object
        ),
        "ut_frontend.bpu.tagesc.agent.update_agent": _module(
            "ut_frontend.bpu.tagesc.agent.update_agent", UpdateAgent=object
        ),
        "ut_frontend.bpu.tagesc.bundle": _module(
            "ut_frontend.bpu.tagesc.bundle",
            BranchPredictDriver=object,
            BranchPredictMonitor=object,
            ControlBundle=object,
            BranchUpdateDriver=object,
        ),
        "ut_frontend.bpu.tagesc.bundle.internal": _module(
            "ut_frontend.bpu.tagesc.bundle.internal", InternalMonitor=object
        ),
        "xspcomm": _module("xspcomm", XData=types.SimpleNamespace(Imme=object())),
    }
    spec = importlib.util.spec_from_file_location("_tage_sc_env_under_test", ENV_PATH)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, stubs):
        spec.loader.exec_module(module)
    return module


class _Signal:
    def __init__(self, value=0):
        self.value = value


class _FakeDut:
    def __init__(self, ready, ready_after=None):
        self.reset = _Signal()
        self.io_reset_vector = _Signal()
        self.ready = ready
        self.ready_after = ready_after
        self.total_steps = 0
        self.post_reset_steps = 0
        self.event = _FakeClockEvent(self)

    async def AStep(self, cycles):
        for _ in range(cycles):
            await self.event.wait()


class _FakeClockEvent:
    def __init__(self, dut):
        self.dut = dut

    async def wait(self):
        self.dut.total_steps += 1
        if self.dut.reset.value == 0:
            self.dut.post_reset_steps += 1
            if self.dut.ready_after == self.dut.post_reset_steps:
                self.dut.ready.value = 1
        await asyncio.sleep(0)


class TestTageSCResetTimeout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.env_module = _load_env_module()

    def make_env(self, ready=0, ready_after=None):
        ready_signal = _Signal(ready)
        dut = _FakeDut(ready_signal, ready_after)
        env = self.env_module.TageSCEnv.__new__(self.env_module.TageSCEnv)
        env.dut = dut
        env.ctrl_bundle = types.SimpleNamespace(s1_ready=ready_signal)
        return env, dut

    def test_never_ready_fails_after_exact_cycle_budget(self):
        env, dut = self.make_env()

        with self.assertRaisesRegex(
            TimeoutError,
            "TAGE-SC reset timed out waiting for s1_ready=1 after 3 cycles",
        ):
            asyncio.run(env.reset_dut(timeout_cycles=3))

        self.assertEqual(dut.post_reset_steps, 3)
        self.assertEqual(dut.total_steps, 4)
        self.assertEqual(dut.reset.value, 0)
        self.assertEqual(dut.io_reset_vector.value, 0x80000000)

    def test_ready_path_returns_on_first_observed_ready_cycle(self):
        env, dut = self.make_env(ready_after=3)

        self.assertIsNone(asyncio.run(env.reset_dut(timeout_cycles=5)))

        self.assertEqual(dut.post_reset_steps, 3)
        self.assertEqual(dut.total_steps, 4)

    def test_ready_on_final_budget_cycle_succeeds(self):
        env, dut = self.make_env(ready_after=3)

        self.assertIsNone(asyncio.run(env.reset_dut(timeout_cycles=3)))

        self.assertEqual(dut.post_reset_steps, 3)
        self.assertEqual(dut.total_steps, 4)

    def test_ready_high_still_preserves_value_trigger_delay(self):
        env, dut = self.make_env(ready=1)

        self.assertIsNone(asyncio.run(env.reset_dut(timeout_cycles=5)))

        self.assertEqual(dut.post_reset_steps, 1)
        self.assertEqual(dut.total_steps, 2)

    def test_non_positive_budget_is_rejected_before_reset(self):
        for timeout_cycles in (0, -1):
            with self.subTest(timeout_cycles=timeout_cycles):
                env, dut = self.make_env(ready=1)

                with self.assertRaisesRegex(
                    ValueError, "timeout_cycles must be greater than zero"
                ):
                    asyncio.run(env.reset_dut(timeout_cycles=timeout_cycles))

                self.assertEqual(dut.total_steps, 0)
                self.assertEqual(dut.reset.value, 0)


if __name__ == "__main__":
    unittest.main()
