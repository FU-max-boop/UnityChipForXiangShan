import asyncio
import importlib
import importlib.util
import sys
import types
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).parents[1]


class TimingMonitorError(RuntimeError):
    pass


class Signal:
    def __init__(self, value=0):
        self.value = value


class FailingSignal:
    @property
    def value(self):
        raise TimingMonitorError("synthetic timing signal failure")


class FakeDut:
    def __init__(self):
        self.reset = Signal()
        self.step_ris_callbacks = []

    def InitClock(self, _name):
        pass

    def Step(self, _cycles):
        pass

    def StepRis(self, callback):
        self.step_ris_callbacks.append(callback)

    def GetInternalSignal(self, _name, use_vpi=False):
        return Signal()


class FakeRequest:
    def __init__(self):
        self.dut = FakeDut()
        self.cov_groups = []

    def create_dut(self, _dut_class):
        return self.dut

    def add_cov_groups(self, groups):
        if isinstance(groups, list):
            self.cov_groups.extend(groups)
        else:
            self.cov_groups.append(groups)


class CoverageGroup:
    def __init__(self, name):
        self.name = name

    def sample(self):
        pass


class WayLookupBundle:
    def __init__(self):
        self.io = types.SimpleNamespace(_flush=FailingSignal())

    async def step(self, _cycles=1):
        await asyncio.sleep(0)


class WayLookupEnv:
    def __init__(self, dut):
        self.dut = dut
        self.bundle = WayLookupBundle()


class MissUnitEnv:
    def __init__(self, dut):
        self.dut = dut
        self.bundle = types.SimpleNamespace(
            io=types.SimpleNamespace(
                _mem=types.SimpleNamespace(
                    _grant=types.SimpleNamespace(_valid=FailingSignal())
                )
            )
        )


def load_fixture_module(monkeypatch, unit):
    tasks = []
    clock_tasks = []
    logs = []

    def create_task(coro):
        task = asyncio.create_task(coro)
        tasks.append(task)
        return task

    async def clock_loop():
        await asyncio.Event().wait()

    def start_clock(_dut):
        task = asyncio.create_task(clock_loop())
        task.set_name("__clock_loop")
        clock_tasks.append(task)

    toffee = types.ModuleType("toffee")
    toffee.info = logs.append
    toffee.start_clock = start_clock
    toffee.create_task = create_task
    monkeypatch.setitem(sys.modules, "toffee", toffee)

    toffee_test = types.ModuleType("toffee_test")
    toffee_test.fixture = lambda function: function
    toffee_test.ToffeeRequest = object
    monkeypatch.setitem(sys.modules, "toffee_test", toffee_test)

    dut = types.ModuleType("dut")
    dut.__path__ = []
    dut_module = types.ModuleType(f"dut.{unit['dut_module']}")
    setattr(dut_module, unit["dut_class"], object)
    monkeypatch.setitem(sys.modules, "dut", dut)
    monkeypatch.setitem(sys.modules, dut_module.__name__, dut_module)

    package_name = f"ut_frontend.icache.{unit['package']}"
    package = importlib.import_module(package_name)
    env_module = types.ModuleType(f"{package_name}.env")
    env_module.__path__ = []
    setattr(env_module, unit["env_import_name"], unit["env_class"])
    monkeypatch.setattr(package, "env", env_module, raising=False)
    monkeypatch.setitem(sys.modules, env_module.__name__, env_module)

    coverage_module_name = f"{env_module.__name__}.{unit['coverage_module']}"
    coverage_module = types.ModuleType(coverage_module_name)
    setattr(coverage_module, unit["coverage_factory_name"], unit["coverage_factory"])
    monkeypatch.setitem(sys.modules, coverage_module_name, coverage_module)

    fixture_path = REPO_ROOT / unit["fixture_path"]
    spec = importlib.util.spec_from_file_location(
        f"{package_name}.test._fixture_under_test", fixture_path
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, tasks, clock_tasks, logs


def waylookup_coverage(_bundle, _dut):
    return {
        "regular": [],
        "timing": [CoverageGroup("flush"), CoverageGroup("effects")],
    }


def missunit_coverage(_bundle, _dut):
    return {"regular": [], "timing": [CoverageGroup("timing")]}


UNITS = [
    {
        "id": "waylookup",
        "package": "waylookup",
        "dut_module": "WayLookup",
        "dut_class": "DUTWayLookup",
        "env_import_name": "WayLookupEnv",
        "env_class": WayLookupEnv,
        "coverage_module": "waylookup_functionalcoverage",
        "coverage_factory_name": "create_waylookup_coverage_groups",
        "coverage_factory": waylookup_coverage,
        "fixture_path": "ut_frontend/icache/waylookup/test/waylookup_fixture.py",
        "fixture_name": "waylookup_env",
        "task_name": "waylookup_timing_cov",
        "log_prefix": "Timing monitor exception:",
        "timing_group_names": ["flush", "effects"],
        "step_ris_count": 0,
    },
    {
        "id": "missunit",
        "package": "missunit",
        "dut_module": "ICacheMissUnit",
        "dut_class": "DUTICacheMissUnit",
        "env_import_name": "ICacheMissUnitEnv",
        "env_class": MissUnitEnv,
        "coverage_module": "missunit_coverage",
        "coverage_factory_name": "create_all_coverage_groups",
        "coverage_factory": missunit_coverage,
        "fixture_path": "ut_frontend/icache/missunit/test/missunit_fixture.py",
        "fixture_name": "icachemissunit_env",
        "task_name": "missunit_timing_cov",
        "log_prefix": "[TimingCov] monitor exception:",
        "timing_group_names": ["timing"],
        "step_ris_count": 1,
    },
]


@pytest.mark.parametrize("unit", UNITS, ids=lambda unit: unit["id"])
def test_timing_monitor_failure_reaches_fixture_teardown(monkeypatch, unit):
    async def scenario():
        module, tasks, clock_tasks, logs = load_fixture_module(monkeypatch, unit)
        fixture = getattr(module, unit["fixture_name"])
        request = FakeRequest()
        generator = fixture(request)

        await generator.__anext__()
        await asyncio.sleep(0)

        assert len(tasks) == 1
        assert len(clock_tasks) == 1
        assert tasks[0].get_name() == unit["task_name"]
        assert tasks[0].done()

        # Even if another lifecycle hook has retrieved the task's exception,
        # fixture teardown must still propagate it to pytest.
        result = await asyncio.gather(tasks[0], return_exceptions=True)
        assert isinstance(result[0], TimingMonitorError)
        with pytest.raises(TimingMonitorError, match="synthetic timing signal failure"):
            await generator.__anext__()

        assert any(message.startswith(unit["log_prefix"]) for message in logs)
        assert [group.name for group in request.cov_groups] == unit[
            "timing_group_names"
        ]
        assert len(request.dut.step_ris_callbacks) == unit["step_ris_count"]
        assert clock_tasks[0].cancelled()

    asyncio.run(scenario())
