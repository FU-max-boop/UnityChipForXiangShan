import toffee
from toffee import ClockCycles

from dut.Tage_SC import DUTTage_SC
from ut_frontend.bpu.tagesc.agent import PredictAgent
from ut_frontend.bpu.tagesc.agent.update_agent import UpdateAgent
from ut_frontend.bpu.tagesc.bundle import BranchPredictDriver, BranchPredictMonitor, ControlBundle, BranchUpdateDriver
from ut_frontend.bpu.tagesc.bundle.internal import InternalMonitor
from xspcomm import XData


# The current 2K-entry base table takes 2048 cycles to reset.
RESET_READY_TIMEOUT_CYCLES = 4096


class TageSCEnv(toffee.Env):
    def __init__(self, dut: DUTTage_SC):
        super().__init__()
        self.dut = dut
        self.predict_driver = BranchPredictDriver.from_prefix("io_in_").bind(dut)
        self.predict_monitor = BranchPredictMonitor.from_prefix("io_out_").bind(dut)
        self.update_driver = BranchUpdateDriver.from_prefix("io_update_").bind(dut)
        self.ctrl_bundle = ControlBundle.from_prefix("io_").bind(dut)
        self.internal_monitor = InternalMonitor.from_prefix("Tage_SC_").bind(dut)

        self.predict_agent = PredictAgent(self.predict_driver, self.predict_monitor, self.ctrl_bundle)
        self.update_agent = UpdateAgent(self.update_driver)

        # set imm mode
        self.dut.reset.SetWriteMode(XData.Imme)

        # set agent size
        self.predict_agent.start_monitor("get_tage_prediction", 10)
        self.predict_agent.start_monitor("get_sc_prediction", 10)
        self.predict_agent.start_monitor("get_meta_value", 10)

        # initial state
        self.ctrl_bundle.set_all(0)
        self.ctrl_bundle.ctrl.tage_enable.value = 1
        self.ctrl_bundle.ctrl.sc_enable.value = 1
        self.predict_driver.set_all(0)
        self.update_driver.set_all(0)

    async def reset_dut(self, timeout_cycles: int = RESET_READY_TIMEOUT_CYCLES):
        if timeout_cycles <= 0:
            raise ValueError("timeout_cycles must be greater than zero")

        self.dut.reset.value = 1
        self.dut.io_reset_vector.value = 0x80000000
        await self.dut.AStep(1)
        self.dut.reset.value = 0
        for _ in range(timeout_cycles):
            await ClockCycles(self.dut, 1)
            if self.ctrl_bundle.s1_ready.value == 1:
                return
        raise TimeoutError(
            f"TAGE-SC reset timed out waiting for s1_ready=1 after {timeout_cycles} cycles"
        )
