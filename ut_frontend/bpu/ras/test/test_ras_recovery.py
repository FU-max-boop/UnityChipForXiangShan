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


import toffee_test

from dut.RAS import DUTRAS


RAS_SPEC_DEPTH = 32
RECOVERY_TOSW = RAS_SPEC_DEPTH - 3


def initialize_inputs(dut):
    """Make every generated input deterministic before the first clock edge."""
    for name, pin in vars(dut).items():
        if getattr(pin, "mIOType", None) == 0 and name != "clock":
            pin.AsImmWrite()
            pin.value = 0


def test_non_call_commit_recovers_speculative_overflow(ras_dut):
    """Committed progress must release RAS backpressure (KMH22-397)."""
    dut = ras_dut
    assert dut.io_s1_ready.value == 1

    # Restore a speculative pointer just beyond the near-overflow threshold.
    # This uses only public RAS inputs and the same stimulus on old/new RTL.
    dut.io_ctrl_ras_enable.value = 1
    dut.io_redirect_valid.value = 1
    dut.io_redirect_bits_level.value = 0
    dut.io_redirect_bits_cfiUpdate_TOSW_flag.value = 0
    dut.io_redirect_bits_cfiUpdate_TOSW_value.value = RECOVERY_TOSW
    dut.io_redirect_bits_cfiUpdate_TOSR_flag.value = 0
    dut.io_redirect_bits_cfiUpdate_TOSR_value.value = RECOVERY_TOSW - 1
    dut.io_redirect_bits_cfiUpdate_NOS_flag.value = 0
    dut.io_redirect_bits_cfiUpdate_NOS_value.value = RECOVERY_TOSW - 2
    dut.Step(1)
    dut.io_redirect_valid.value = 0
    dut.Step(2)

    assert dut.io_s1_ready.value == 0, "test setup must apply RAS near-overflow backpressure"

    # A committed non-call/non-return still proves forward progress. RASStack
    # must catch its committed boundary up even though neither push nor pop is
    # requested. The TOSW pointer occupies the low six bits of update meta.
    dut.io_update_valid.value = 1
    dut.io_update_bits_meta.value = RECOVERY_TOSW
    dut.Step(1)
    dut.io_update_valid.value = 0
    dut.Step(2)

    assert dut.io_s1_ready.value == 1, "committed progress must release RAS backpressure"


@toffee_test.fixture
async def ras_dut(toffee_request: toffee_test.ToffeeRequest):
    dut = toffee_request.create_dut(DUTRAS)
    initialize_inputs(dut)
    dut.InitClock("clock")
    dut.reset.value = 1
    dut.Step(2)
    dut.reset.value = 0
    dut.Step(1)
    yield dut
