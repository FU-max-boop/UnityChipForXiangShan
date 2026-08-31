import asyncio
import importlib.util
import logging
import sys
import types
from enum import IntEnum
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).parents[1]


class MMIOState(IntEnum):
    STATE_IDLE = 0
    STATE_COMMITED = 10


class FakeCycleInfo:
    def workable_randomize(self):
        pass

    def __repr__(self):
        return "FakeCycleInfo(stalled=True)"


class FakeRequest:
    def randomize_with_cycles(self, _cycle_info):
        pass


def load_mmio_states_module(monkeypatch):
    package_name = "_ifu_mmio_resend_test"
    test_package_name = f"{package_name}.test"
    module_name = f"{test_package_name}.mmio_states_test"

    package = types.ModuleType(package_name)
    package.__path__ = []
    test_package = types.ModuleType(test_package_name)
    test_package.__path__ = []
    fixture_module = types.ModuleType(f"{test_package_name}.top_test_fixture")
    fixture_module.ifu_top_env = object()
    agent_module = types.ModuleType(f"{package_name}.agent")
    agent_module.OutsideAgent = object
    datadef_module = types.ModuleType(f"{package_name}.datadef")
    datadef_module.MMIOCycleInfo = FakeCycleInfo
    datadef_module.MMIOReq = FakeRequest
    datadef_module.PbmtAssist = object
    datadef_module.MMIOState = MMIOState
    datadef_module.mmio_data_logger_instance = object()
    env_module = types.ModuleType(f"{package_name}.env")
    env_module.IFUReceiverModel = object
    toffee_test = types.ModuleType("toffee_test")
    toffee_test.testcase = lambda function: function

    for name, module in {
        package_name: package,
        test_package_name: test_package,
        fixture_module.__name__: fixture_module,
        agent_module.__name__: agent_module,
        datadef_module.__name__: datadef_module,
        env_module.__name__: env_module,
        "toffee_test": toffee_test,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)

    source = (
        REPO_ROOT
        / "ut_frontend"
        / "ifu"
        / "ifu_top"
        / "test"
        / "mmio_states_test.py"
    )
    spec = importlib.util.spec_from_file_location(module_name, source)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, module_name, module)
    spec.loader.exec_module(module)
    return module


class FakeReference:
    def __init__(self):
        self.setup_calls = 0
        self.compare_calls = 0

    def set_up_before_mmio_states(self, _cycle_info):
        self.setup_calls += 1

    def deal_with_single_mmio_req(self, _request):
        self.compare_calls += 1
        return [MMIOState.STATE_IDLE]


class FakeAgent:
    def __init__(self, states=(), compare_error=None, reset_error=None):
        self.states = iter(states)
        self.compare_error = compare_error
        self.reset_error = reset_error
        self.setup_calls = 0
        self.compare_calls = 0
        self.reset_calls = 0

    async def set_up_before_mmio_states(self, _cycle_info):
        self.setup_calls += 1

    async def cmp_single_mmio_req(self, _request, _reference_state):
        self.compare_calls += 1
        if self.compare_error is not None:
            raise self.compare_error
        return [next(self.states, MMIOState.STATE_IDLE)]

    async def reset_mmio_state(self):
        self.reset_calls += 1
        if self.reset_error is not None:
            raise self.reset_error


def test_stalled_resend_uses_exact_budget_and_resets(monkeypatch):
    module = load_mmio_states_module(monkeypatch)

    async def scenario():
        agent = FakeAgent()
        reference = FakeReference()

        with pytest.raises(TimeoutError) as exc_info:
            await module.random_once_req(agent, reference, max_cycles=3)

        message = str(exc_info.value)
        assert "max_cycles=3" in message
        assert "last_state=<MMIOState.STATE_IDLE: 0>" in message
        assert "cycle_info=FakeCycleInfo(stalled=True)" in message
        assert agent.setup_calls == 1
        assert reference.setup_calls == 1
        assert agent.compare_calls == 3
        assert reference.compare_calls == 3
        assert agent.reset_calls == 1

    asyncio.run(scenario())


def test_committed_resend_returns_early_and_resets(monkeypatch):
    module = load_mmio_states_module(monkeypatch)

    async def scenario():
        agent = FakeAgent(
            states=(MMIOState.STATE_IDLE, MMIOState.STATE_COMMITED)
        )
        reference = FakeReference()

        result = await module.random_once_req(agent, reference, max_cycles=5)

        assert result is None
        assert agent.compare_calls == 2
        assert reference.compare_calls == 2
        assert agent.reset_calls == 1

    asyncio.run(scenario())


def test_comparison_failure_still_resets(monkeypatch):
    module = load_mmio_states_module(monkeypatch)

    async def scenario():
        failure = RuntimeError("synthetic comparison failure")
        agent = FakeAgent(compare_error=failure)
        reference = FakeReference()

        with pytest.raises(RuntimeError, match="synthetic comparison failure"):
            await module.random_once_req(agent, reference, max_cycles=5)

        assert agent.compare_calls == 1
        assert reference.compare_calls == 1
        assert agent.reset_calls == 1

    asyncio.run(scenario())


def test_reset_failure_does_not_mask_primary_comparison_failure(
    monkeypatch, caplog
):
    module = load_mmio_states_module(monkeypatch)

    async def scenario():
        primary = LookupError("primary comparison failure")
        cleanup = RuntimeError("synthetic reset failure")
        agent = FakeAgent(compare_error=primary, reset_error=cleanup)
        reference = FakeReference()

        with caplog.at_level(logging.ERROR):
            with pytest.raises(LookupError) as exc_info:
                await module.random_once_req(agent, reference, max_cycles=5)

        assert exc_info.value is primary
        assert agent.reset_calls == 1
        assert "MMIO state reset failed" in caplog.text
        assert "synthetic reset failure" in caplog.text

    asyncio.run(scenario())


def test_reset_failure_does_not_mask_bounded_timeout(monkeypatch, caplog):
    module = load_mmio_states_module(monkeypatch)

    async def scenario():
        agent = FakeAgent(reset_error=RuntimeError("synthetic reset failure"))
        reference = FakeReference()

        with caplog.at_level(logging.ERROR):
            with pytest.raises(TimeoutError, match="max_cycles=2"):
                await module.random_once_req(agent, reference, max_cycles=2)

        assert agent.compare_calls == 2
        assert agent.reset_calls == 1
        assert "synthetic reset failure" in caplog.text

    asyncio.run(scenario())


def test_reset_failure_propagates_when_no_primary_failure(monkeypatch):
    module = load_mmio_states_module(monkeypatch)

    async def scenario():
        cleanup = RuntimeError("synthetic reset failure")
        agent = FakeAgent(
            states=(MMIOState.STATE_COMMITED,), reset_error=cleanup
        )
        reference = FakeReference()

        with pytest.raises(RuntimeError) as exc_info:
            await module.random_once_req(agent, reference, max_cycles=2)

        assert exc_info.value is cleanup
        assert agent.compare_calls == 1
        assert agent.reset_calls == 1

    asyncio.run(scenario())


def test_random_resend_timeout_adds_seed_and_episode(monkeypatch):
    module = load_mmio_states_module(monkeypatch)

    async def scenario():
        async def fail_resend(_agent, _reference):
            raise TimeoutError("bounded resend failure")

        env = types.SimpleNamespace(
            top_agent=object(),
            ifu_receiver_model=object(),
        )
        monkeypatch.setattr(module, "random_once_req", fail_resend)
        monkeypatch.setattr(module.time, "time_ns", lambda: 12345)

        with pytest.raises(TimeoutError) as exc_info:
            await module.test_random_resends(env)

        assert str(exc_info.value) == (
            "bounded resend failure; seed=12345; episode=0"
        )
        assert isinstance(exc_info.value.__cause__, TimeoutError)

    asyncio.run(scenario())
