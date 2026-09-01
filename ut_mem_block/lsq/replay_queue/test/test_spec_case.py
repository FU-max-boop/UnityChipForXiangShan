import os
import random

import pytest
import toffee_test
import toffee
from dut.LoadQueueReplay import DUTLoadQueueReplay
from .checkpoints_replay_static import init_replay_funcov
from ..util.dataclass import IORedirect, IOEnq, StoreAddrIn, StoreDataIn, TLChannel, ReadySqPtr, IOldWbPtr, L2Hint, TlbHint
from ..env.LoadQueueReplayEnv import LoadQueueReplayEnv
from toffee import Executor

@toffee_test.testcase
async def test_ctl_update(loadqueue_replay_env: LoadQueueReplayEnv):
    await loadqueue_replay_env.agent.reset()
    redirect = IORedirect(valid=True, robIdx_flag=True, robIdx_value=200, level=0)
    enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[True, False, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=213,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=False, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True)
    ]
    inner = await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    allocated = []
    for i in range(72):
        allocated.append(getattr(inner._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 1

    await loadqueue_replay_env.agent.reset()
    redirect = IORedirect(valid=True, robIdx_flag=True, robIdx_value=200, level=0)
    enq = [IOEnq(valid=False, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[True, False, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=113,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, True, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, True, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=89,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, False, False, True, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True)
    ]
    inner = await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    allocated = []
    for i in range(72):
        allocated.append(getattr(inner._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 1

    await loadqueue_replay_env.agent.reset()
    redirect = IORedirect(valid=True, robIdx_flag=True, robIdx_value=200, level=0)
    enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[True, False, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=113,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, True, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, True, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=89,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, False, False, True, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True)
    ]
    inner = await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    allocated = []
    for i in range(72):
        allocated.append(getattr(inner._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 2

    loadqueue_replay_env.agent.bundle.io._redirect._valid.value = True
    loadqueue_replay_env.agent.bundle.io._redirect._bits._robIdx._value.value = 7
    await loadqueue_replay_env.agent.bundle.step(2)
    allocated = []
    for i in range(72):
        allocated.append(getattr(loadqueue_replay_env.agent.bundle.LoadQueueReplay._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 0

    await loadqueue_replay_env.agent.reset()
    redirect = IORedirect(valid=True, robIdx_flag=True, robIdx_value=200, level=0)
    enq = [IOEnq(valid=False, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[True, False, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=False, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=113,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, True, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=False, exceptionVec=[False, False, True, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=89,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, False, False, True, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True)
    ]
    inner = await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    allocated = []
    for i in range(72):
        allocated.append(getattr(inner._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 0

@toffee_test.testcase
async def test_ctl_blocking(loadqueue_replay_env: LoadQueueReplayEnv):
    await loadqueue_replay_env.agent.reset()
    redirect = IORedirect(valid=True, robIdx_flag=True, robIdx_value=200, level=0)
    enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=21,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=22, rep_info_last_beat=True,
            rep_info_causes=[True, False, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=113,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, True, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, True, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=89,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=28,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=29, rep_info_last_beat=True,
            rep_info_causes=[False, False, True, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True)
    ]
    inner = await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    assert inner._blocking._0.value == 1 and inner._blocking._0.value == 1
    stAddrReadySqPtr = ReadySqPtr(flag=True, value=24)
    sqEmpty = True
    stDataReadyVec = [False for i in range(56)]
    stAddrReadyVec_int = 0x00000000200000
    stAddrReadyVec_str = bin(stAddrReadyVec_int)[2:]
    padding_length = 56 - len(stAddrReadyVec_str)
    stAddrReadyVec = [0] * padding_length + [int(bit) for bit in stAddrReadyVec_str]
    stDataReadySqPtr = ReadySqPtr()
    store_addr_in_instance = [StoreAddrIn(), StoreAddrIn()]
    store_data_in_instance = [StoreDataIn(), StoreDataIn()]
    tl_channel_instance = TLChannel()
    rarFull = True
    rawFull = True
    ioldwbptr_instance = IOldWbPtr()
    tlb_hint_instance = TlbHint()
    inner = await loadqueue_replay_env.agent.Update_blocking(stDataReadySqPtr, stAddrReadySqPtr, sqEmpty, store_addr_in_instance,
                                                                store_data_in_instance, stAddrReadyVec, stDataReadyVec, tlb_hint_instance,
                                                                tl_channel_instance, rarFull, ioldwbptr_instance, rawFull)
    assert inner._scheduled._0.value == 1 and inner._blocking._0.value == 0 and inner._blocking._1.value == 0 and inner._blocking._2.value == 0

    redirect = IORedirect(valid=False, robIdx_flag=True, robIdx_value=200, level=0)
    enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=21,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=22, rep_info_last_beat=True,
            rep_info_causes=[True, False, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=False, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=113,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, True, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=89,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=28,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=29, rep_info_last_beat=True,
            rep_info_causes=[False, False, True, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True)
    ]
    stAddrReadySqPtr = ReadySqPtr(flag=True, value=24)
    sqEmpty = False
    stAddrReadyVec = [False for i in range(56)]
    stDataReadyVec_int = 0x000000000000F0
    stDataReadyVec_str = bin(stDataReadyVec_int)[2:]
    padding_length = 56 - len(stDataReadyVec_str)
    stDataReadyVec = [0] * padding_length + [int(bit) for bit in stDataReadyVec_str]
    stDataReadySqPtr = ReadySqPtr(flag=True, value=23)
    store_addr_in_instance = [StoreAddrIn(), StoreAddrIn()]
    store_data_in_instance = [StoreDataIn(), StoreDataIn()]
    tl_channel_instance = TLChannel()
    rarFull = True
    rawFull = True
    ioldwbptr_instance = IOldWbPtr()
    tlb_hint_instance = TlbHint()
    async with Executor() as exec:
        exec(loadqueue_replay_env.agent.Update_queue(enq, redirect))
        exec(loadqueue_replay_env.agent.Update_blocking(stDataReadySqPtr, stAddrReadySqPtr, sqEmpty, store_addr_in_instance,
                                                        store_data_in_instance, stAddrReadyVec, stDataReadyVec, tlb_hint_instance,
                                                        tl_channel_instance, rarFull, ioldwbptr_instance, rawFull))
    assert inner._blocking._2.value == 1

@toffee_test.testcase
async def test_diff_channel(loadqueue_replay_env: LoadQueueReplayEnv):
    await loadqueue_replay_env.agent.reset()
    for i in range(72):
        redirect = IORedirect(valid=False, robIdx_flag=True, robIdx_value=200, level=0)
        enq = [IOEnq(valid=False, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i, uopIdx=i, robIdx_flag=True, robIdx_value=i,
                loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=i, sqIdx_flag=True, sqIdx_value=i,
                vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=i, rep_info_mshr_id=i,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, True, False, False, False, False, False, False, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, True, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i+1, uopIdx=i+1, robIdx_flag=True, robIdx_value=i+1,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=i+1, sqIdx_flag=True, sqIdx_value=i+1,
                vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=i+1, rep_info_mshr_id=i+1,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i+1,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i+1, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, False, False, True, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i+2, uopIdx=i+2, robIdx_flag=True, robIdx_value=i+2,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=i+2, sqIdx_flag=True, sqIdx_value=i+2,
                vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=i+2, rep_info_mshr_id=i+2,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i+2,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i+2, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, True, False, False, True],
                rep_info_tlb_id=6, rep_info_tlb_full=True)
        ]
        await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    allocated = []
    for i in range(72):
        allocated.append(getattr(loadqueue_replay_env.agent.bundle.LoadQueueReplay._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 72

    await loadqueue_replay_env.agent.reset()
    for i in range(72):
        redirect = IORedirect(valid=False, robIdx_flag=True, robIdx_value=200, level=0)
        enq = [IOEnq(valid=True, exceptionVec=[False, False, True, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i, uopIdx=i, robIdx_flag=True, robIdx_value=i,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=i, sqIdx_flag=True, sqIdx_value=i,
                vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=i, rep_info_mshr_id=i,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, True, False, False, False, False, False, False, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i+1, uopIdx=i+1, robIdx_flag=True, robIdx_value=i+1,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=i+1, sqIdx_flag=True, sqIdx_value=i+1,
                vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=i+1, rep_info_mshr_id=i+1,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i+1,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i+1, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, False, False, True, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=False, exceptionVec=[False, False, False, True, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i+2, uopIdx=i+2, robIdx_flag=True, robIdx_value=i+2,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=i+2, sqIdx_flag=True, sqIdx_value=i+2,
                vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=i+2, rep_info_mshr_id=i+2,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i+2,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i+2, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, True, False, False, True],
                rep_info_tlb_id=6, rep_info_tlb_full=True)
        ]
        await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    allocated = []
    for i in range(72):
        allocated.append(getattr(loadqueue_replay_env.agent.bundle.LoadQueueReplay._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 72

    await loadqueue_replay_env.agent.reset()
    for i in range(72):
        redirect = IORedirect(valid=False, robIdx_flag=True, robIdx_value=200, level=0)
        enq = [IOEnq(valid=True, exceptionVec=[False, False, True, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i, uopIdx=i, robIdx_flag=True, robIdx_value=i,
                loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=i, sqIdx_flag=True, sqIdx_value=i,
                vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=i, rep_info_mshr_id=i,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, True, False, False, False, False, False, False, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=False, exceptionVec=[False, False, True, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i+1, uopIdx=i+1, robIdx_flag=True, robIdx_value=i+1,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=i+1, sqIdx_flag=True, sqIdx_value=i+1,
                vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=i+1, rep_info_mshr_id=i+1,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i+1,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i+1, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, False, False, True, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, True, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i+2, uopIdx=i+2, robIdx_flag=True, robIdx_value=i+2,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=i+2, sqIdx_flag=True, sqIdx_value=i+2,
                vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=True, handledByMSHR=False, schedIndex=i+2, rep_info_mshr_id=i+2,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i+2,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i+2, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, True, False, False, True],
                rep_info_tlb_id=6, rep_info_tlb_full=True)
        ]
        await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    allocated = []
    for i in range(72):
        allocated.append(getattr(loadqueue_replay_env.agent.bundle.LoadQueueReplay._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 72

@pytest.mark.xfail(raises=AssertionError)
@toffee_test.testcase
async def test_queue_full(loadqueue_replay_env: LoadQueueReplayEnv):
    await loadqueue_replay_env.agent.reset()
    for i in range(24):
        redirect = IORedirect(valid=False, robIdx_flag=True, robIdx_value=200, level=0)
        enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i, uopIdx=i, robIdx_flag=True, robIdx_value=i,
                loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=i, sqIdx_flag=True, sqIdx_value=i,
                vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=i, rep_info_mshr_id=i,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, True, False, False, False, False, False, False, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i+1, uopIdx=i+1, robIdx_flag=True, robIdx_value=i+1,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=i+1, sqIdx_flag=True, sqIdx_value=i+1,
                vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=i+1, rep_info_mshr_id=i+1,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i+1,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i+1, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, False, False, True, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=i+2, uopIdx=i+2, robIdx_flag=True, robIdx_value=i+2,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=i+2, sqIdx_flag=True, sqIdx_value=i+2,
                vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=i+2, rep_info_mshr_id=i+2,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=i+2,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=i+2, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, True, False, False, True],
                rep_info_tlb_id=6, rep_info_tlb_full=True)
        ]
        stAddrReadySqPtr = ReadySqPtr(flag=True, value=24)
        sqEmpty = False
        stAddrReadyVec_int = 0x00000000200000
        stAddrReadyVec_str = bin(stAddrReadyVec_int)[2:]
        padding_length = 56 - len(stAddrReadyVec_str)
        stAddrReadyVec = [0] * padding_length + [int(bit) for bit in stAddrReadyVec_str]
        stDataReadyVec_int = 0x000000000000F0
        stDataReadyVec_str = bin(stDataReadyVec_int)[2:]
        padding_length = 56 - len(stDataReadyVec_str)
        stDataReadyVec = [0] * padding_length + [int(bit) for bit in stDataReadyVec_str]
        stDataReadySqPtr = ReadySqPtr(flag=True, value=23)
        store_addr_in_instance = [StoreAddrIn(), StoreAddrIn()]
        store_data_in_instance = [StoreDataIn(), StoreDataIn()]
        tl_channel_instance = TLChannel()
        rarFull = True
        rawFull = True
        ioldwbptr_instance = IOldWbPtr()
        tlb_hint_instance = TlbHint()
        async with Executor() as exec:
            exec(loadqueue_replay_env.agent.Update_queue(enq, redirect))
            exec(loadqueue_replay_env.agent.Update_blocking(stDataReadySqPtr, stAddrReadySqPtr, sqEmpty, store_addr_in_instance,
                                                            store_data_in_instance, stAddrReadyVec, stDataReadyVec, tlb_hint_instance,
                                                            tl_channel_instance, rarFull, ioldwbptr_instance, rawFull))
    allocated = []
    for i in range(72):
        allocated.append(getattr(loadqueue_replay_env.agent.bundle.LoadQueueReplay._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 72

    await loadqueue_replay_env.agent.reset()
    for i in range(23):
        redirect = IORedirect(valid=False, robIdx_flag=True, robIdx_value=200, level=0)
        enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
                loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
                vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=21,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=22, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, True, False, False, False, False, False, False, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=113,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
                vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, False, False, True, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=89,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
                vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=28,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=29, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, False, False, False, True, False, False, True],
                rep_info_tlb_id=6, rep_info_tlb_full=True)
        ]
        stAddrReadySqPtr = ReadySqPtr(flag=True, value=24)
        sqEmpty = False
        stAddrReadyVec_int = 0x00000000200000
        stAddrReadyVec_str = bin(stAddrReadyVec_int)[2:]
        padding_length = 56 - len(stAddrReadyVec_str)
        stAddrReadyVec = [0] * padding_length + [int(bit) for bit in stAddrReadyVec_str]
        stDataReadyVec_int = 0x000000000000F0
        stDataReadyVec_str = bin(stDataReadyVec_int)[2:]
        padding_length = 56 - len(stDataReadyVec_str)
        stDataReadyVec = [0] * padding_length + [int(bit) for bit in stDataReadyVec_str]
        stDataReadySqPtr = ReadySqPtr(flag=True, value=23)
        store_addr_in_instance = [StoreAddrIn(), StoreAddrIn()]
        store_data_in_instance = [StoreDataIn(), StoreDataIn()]
        tl_channel_instance = TLChannel()
        rarFull = True
        rawFull = True
        ioldwbptr_instance = IOldWbPtr()
        tlb_hint_instance = TlbHint()
        async with Executor() as exec:
            exec(loadqueue_replay_env.agent.Update_queue(enq, redirect))
            exec(loadqueue_replay_env.agent.Update_blocking(stDataReadySqPtr, stAddrReadySqPtr, sqEmpty, store_addr_in_instance,
                                                            store_data_in_instance, stAddrReadyVec, stDataReadyVec, tlb_hint_instance,
                                                            tl_channel_instance, rarFull, ioldwbptr_instance, rawFull))
    allocated = []
    for i in range(72):
        allocated.append(getattr(loadqueue_replay_env.agent.bundle.LoadQueueReplay._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 69
    redirect = IORedirect(valid=False, robIdx_flag=True, robIdx_value=200, level=0)
    enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, True, True, True],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=21,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=22, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, False, True, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[True, True, True, True, True, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=113,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, False, False, False, False, False, True, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=False, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=89,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=28,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=29, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, False, False, False, True, False, False, True],
            rep_info_tlb_id=6, rep_info_tlb_full=True)
    ]
    inner = await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    allocated = []
    for i in range(72):
        allocated.append(getattr(inner._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    assert allocate == 71
    redirect = IORedirect(valid=False, robIdx_flag=True, robIdx_value=200, level=0)
    enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=21,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=22, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, True, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=False, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=113,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, False, False, False, False, False, True, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=89,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=7,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=28,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=29, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, True, False, False, False, False, False, False, True],
            rep_info_tlb_id=6, rep_info_tlb_full=True)
    ]
    inner = await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    allocated = []
    for i in range(72):
        allocated.append(getattr(inner._allocated, f'_{i}').value)
    allocate = allocated.count(1)
    print("queue_full_info:",loadqueue_replay_env.agent.bundle.LoadQueueReplay_._freeList_io._empty.value)
    assert allocate == 72 and loadqueue_replay_env.agent.bundle.io._lqFull.value == 1

@toffee_test.testcase
async def test_ctl_replay(loadqueue_replay_env: LoadQueueReplayEnv):
    await loadqueue_replay_env.agent.reset()
    redirect = IORedirect(valid=True, robIdx_flag=True, robIdx_value=200, level=0)
    enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=79,
            loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=4,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=21,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=22, rep_info_last_beat=True,
            rep_info_causes=[True, False, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=113,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=5,
            rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
            rep_info_causes=[False, True, False, False, False, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True),
        IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
            ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=89,
            loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
            vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
            elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
            vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=8,
            rep_info_full_fwd=False, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=28,
            rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=29, rep_info_last_beat=True,
            rep_info_causes=[False, False, False, False, True, False, False, False, False, False, False],
            rep_info_tlb_id=6, rep_info_tlb_full=True)
    ]
    inner = await loadqueue_replay_env.agent.Update_queue(enq, redirect)
    assert inner._blocking._0.value == 1 and inner._blocking._0.value == 1
    stAddrReadySqPtr = ReadySqPtr(flag=True, value=24)
    sqEmpty = True
    stDataReadyVec = [False for i in range(56)]
    stAddrReadyVec_int = 0x00000000200000
    stAddrReadyVec_str = bin(stAddrReadyVec_int)[2:]
    padding_length = 56 - len(stAddrReadyVec_str)
    stAddrReadyVec = [0] * padding_length + [int(bit) for bit in stAddrReadyVec_str]
    stDataReadySqPtr = ReadySqPtr()
    store_addr_in_instance = [StoreAddrIn(), StoreAddrIn()]
    store_data_in_instance = [StoreDataIn(), StoreDataIn()]
    tl_channel_instance = TLChannel(valid=True)
    rarFull = True
    rawFull = True
    ioldwbptr_instance = IOldWbPtr()
    tlb_hint_instance = TlbHint()
    await loadqueue_replay_env.agent.Update_blocking(stDataReadySqPtr, stAddrReadySqPtr, sqEmpty, store_addr_in_instance,
                                                                store_data_in_instance, stAddrReadyVec, stDataReadyVec, tlb_hint_instance,
                                                                tl_channel_instance, rarFull, ioldwbptr_instance, rawFull)
    await loadqueue_replay_env.agent.bundle.step(2)
    assert loadqueue_replay_env.agent.bundle.io._replay._0._valid.value == 1 and loadqueue_replay_env.agent.bundle.io._replay._1._valid.value == 1
    l2_hint = L2Hint(valid=True, sourceId=7, isKeyword=False)
    await loadqueue_replay_env.agent.replay(l2_hint)
    assert loadqueue_replay_env.agent.bundle.io._replay._2._valid.value == 1


def _drive_replay_inputs_idle(bundle):
    for lane in range(3):
        getattr(bundle.io._enq, f'_{lane}')._valid.value = False
        getattr(bundle.io._replay, f'_{lane}')._ready.value = False
    bundle.io._redirect._valid.value = False
    bundle.io._l2_hint._valid.value = False
    bundle.io._tl_d_channel._valid.value = False
    bundle.io._tlb_hint_resp._valid.value = False
    for lane in range(2):
        getattr(bundle.io._storeAddrIn, f'_{lane}')._valid.value = False
        getattr(bundle.io._storeDataIn, f'_{lane}')._valid.value = False
    for name in ('_loadMisalignFull', '_rarFull', '_rawFull', '_sqEmpty'):
        getattr(bundle.io, name).value = False
    for name in ('_stAddrReadySqPtr', '_stDataReadySqPtr', '_ldWbPtr'):
        pointer = getattr(bundle.io, name)
        pointer._flag.value = False
        pointer._value.value = 0
    for index in range(56):
        getattr(bundle.io._stAddrReadyVec, f'_{index}').value = False
        getattr(bundle.io._stDataReadyVec, f'_{index}').value = False


_C_MA = 0
_C_TM = 1
_C_FF = 2
_C_DM = 4
_C_RAR = 7
_C_RAW = 8
_C_MF = 10


def _one_hot_cause(bit):
    causes = [False] * 11
    causes[bit] = True
    return causes


def _blocking_entry(cause_bit, key, rob_idx):
    return IOEnq(
        valid=True,
        robIdx_flag=False,
        robIdx_value=rob_idx,
        loadWaitStrict=True,
        lqIdx_flag=False,
        lqIdx_value=10,
        sqIdx_flag=False,
        sqIdx_value=10,
        handledByMSHR=cause_bit == _C_DM,
        rep_info_mshr_id=key,
        rep_info_full_fwd=False,
        rep_info_data_inv_sq_idx_flag=False,
        rep_info_data_inv_sq_idx_value=key,
        rep_info_addr_inv_sq_idx_flag=False,
        rep_info_addr_inv_sq_idx_value=key,
        rep_info_last_beat=True,
        rep_info_causes=_one_hot_cause(cause_bit),
        rep_info_tlb_id=key,
        rep_info_tlb_full=False,
    )


def _entry_values(group, count=3):
    return [getattr(group, f'_{index}').value for index in range(count)]


def _replay_valids(bundle):
    return [
        getattr(bundle.io._replay, f'_{lane}')._valid.value
        for lane in range(3)
    ]


def _blocking_event_valids(bundle):
    return [
        *(getattr(bundle.io._storeAddrIn, f'_{lane}')._valid.value
          for lane in range(2)),
        *(getattr(bundle.io._storeDataIn, f'_{lane}')._valid.value
          for lane in range(2)),
        bundle.io._tlb_hint_resp._valid.value,
        bundle.io._tl_d_channel._valid.value,
    ]


async def _prepare_blocking_matrix(loadqueue_replay_env):
    await loadqueue_replay_env.agent.reset()
    bundle = loadqueue_replay_env.agent.bundle
    _drive_replay_inputs_idle(bundle)
    bundle.io._rarFull.value = True
    bundle.io._rawFull.value = True
    bundle.io._loadMisalignFull.value = True
    # FreeList's canAllocate outputs are registered.
    await bundle.step(1)
    return bundle


async def _pulse_blocking_event(loadqueue_replay_env, event_kind, key):
    store_addr = [StoreAddrIn(), StoreAddrIn()]
    store_data = [StoreDataIn(), StoreDataIn()]
    tlb_hint = TlbHint()
    tl_channel = TLChannel()

    if event_kind == 'store_addr':
        store_addr[0] = StoreAddrIn(
            valid=True,
            sqIdx_flag=False,
            sqIdx_value=key,
            miss=False,
        )
    elif event_kind == 'store_data':
        store_data[0] = StoreDataIn(
            valid=True,
            sqIdx_flag=False,
            sqIdx_value=key,
        )
    elif event_kind == 'tlb':
        tlb_hint = TlbHint(valid=True, id=key, replay_all=False)
    elif event_kind == 'tl_d':
        tl_channel = TLChannel(valid=True, mshrid=key)
    else:
        raise ValueError(f'unknown blocking event: {event_kind}')

    await loadqueue_replay_env.agent.Update_blocking(
        ReadySqPtr(flag=False, value=0),
        ReadySqPtr(flag=False, value=0),
        False,
        store_addr,
        store_data,
        [False] * 56,
        [False] * 56,
        tlb_hint,
        tl_channel,
        True,
        IOldWbPtr(flag=False, value=0),
        True,
    )


_KEYED_BLOCKING_CASES = [
    pytest.param(_C_MA, _C_FF, 'store_addr', id='memory-ambiguity'),
    pytest.param(_C_TM, _C_DM, 'tlb', id='tlb-miss'),
    pytest.param(_C_FF, _C_MA, 'store_data', id='forward-fail'),
    pytest.param(_C_DM, _C_TM, 'tl_d', id='dcache-miss'),
]


@pytest.mark.parametrize('cause_bit,cross_bit,event_kind', _KEYED_BLOCKING_CASES)
@toffee_test.testcase
async def test_keyed_blocking_cause_selectivity(
    loadqueue_replay_env: LoadQueueReplayEnv,
    cause_bit,
    cross_bit,
    event_kind,
):
    bundle = await _prepare_blocking_matrix(loadqueue_replay_env)
    inner = await loadqueue_replay_env.agent.Update_queue(
        [
            _blocking_entry(cause_bit, key=9, rob_idx=21),
            _blocking_entry(cause_bit, key=10, rob_idx=22),
            _blocking_entry(cross_bit, key=9, rob_idx=23),
        ],
        IORedirect(),
    )

    expected_causes = [1 << cause_bit, 1 << cause_bit, 1 << cross_bit]
    assert _entry_values(inner._allocated) == [1, 1, 1]
    assert _entry_values(inner._cause) == expected_causes
    assert _entry_values(inner._blocking) == [1, 1, 1]
    assert _entry_values(inner._scheduled) == [0, 0, 0]
    assert _replay_valids(bundle) == [0, 0, 0]

    await _pulse_blocking_event(loadqueue_replay_env, event_kind, key=9)

    assert _entry_values(inner._allocated) == [1, 1, 1]
    assert _entry_values(inner._cause) == expected_causes
    assert _entry_values(inner._blocking) == [0, 1, 1]
    assert _blocking_event_valids(bundle) == [False] * 6

    await bundle.step(2)
    assert _entry_values(inner._scheduled) == [1, 0, 0]
    assert _replay_valids(bundle) == [1, 0, 0]
    assert bundle.io._replay._0._bits._uop._robIdx._value.value == 21


_LEVEL_BLOCKING_CASES = [
    pytest.param('_rarFull', 0, id='rar-full'),
    pytest.param('_rawFull', 1, id='raw-full'),
    pytest.param('_loadMisalignFull', 2, id='misalign-full'),
]


@pytest.mark.parametrize('gate_name,released_slot', _LEVEL_BLOCKING_CASES)
@toffee_test.testcase
async def test_level_blocking_cause_selectivity(
    loadqueue_replay_env: LoadQueueReplayEnv,
    gate_name,
    released_slot,
):
    bundle = await _prepare_blocking_matrix(loadqueue_replay_env)
    inner = await loadqueue_replay_env.agent.Update_queue(
        [
            _blocking_entry(_C_RAR, key=9, rob_idx=31),
            _blocking_entry(_C_RAW, key=9, rob_idx=32),
            _blocking_entry(_C_MF, key=9, rob_idx=33),
        ],
        IORedirect(),
    )

    assert _entry_values(inner._allocated) == [1, 1, 1]
    assert _entry_values(inner._cause) == [1 << _C_RAR, 1 << _C_RAW, 1 << _C_MF]
    assert _entry_values(inner._blocking) == [1, 1, 1]
    assert _entry_values(inner._scheduled) == [0, 0, 0]
    assert _replay_valids(bundle) == [0, 0, 0]

    gate = getattr(bundle.io, gate_name)
    gate.value = False
    await bundle.step(1)
    gate.value = True

    expected_blocking = [1, 1, 1]
    expected_blocking[released_slot] = 0
    assert _entry_values(inner._blocking) == expected_blocking
    assert _entry_values(inner._scheduled) == [0, 0, 0]
    assert _replay_valids(bundle) == [0, 0, 0]

    await bundle.step(3)
    expected_replay = [0, 0, 0]
    expected_replay[released_slot] = 1
    assert _entry_values(inner._scheduled) == expected_replay
    assert _replay_valids(bundle) == expected_replay
    replay = getattr(bundle.io._replay, f'_{released_slot}')
    assert replay._bits._uop._robIdx._value.value == 31 + released_slot


_STALE_BLOCKING_CASES = [
    pytest.param(_C_MA, 'store_addr', id='memory-ambiguity'),
    pytest.param(_C_TM, 'tlb', id='tlb-miss'),
    pytest.param(_C_FF, 'store_data', id='forward-fail'),
]


@pytest.mark.parametrize('cause_bit,event_kind', _STALE_BLOCKING_CASES)
@toffee_test.testcase
async def test_matching_event_before_enqueue_is_not_reused(
    loadqueue_replay_env: LoadQueueReplayEnv,
    cause_bit,
    event_kind,
):
    bundle = await _prepare_blocking_matrix(loadqueue_replay_env)
    await _pulse_blocking_event(loadqueue_replay_env, event_kind, key=9)
    assert _blocking_event_valids(bundle) == [False] * 6

    inner = await loadqueue_replay_env.agent.Update_queue(
        [_blocking_entry(cause_bit, key=9, rob_idx=41), IOEnq(), IOEnq()],
        IORedirect(),
    )

    assert _entry_values(inner._allocated) == [1, 0, 0]
    assert inner._cause._0.value == 1 << cause_bit
    assert inner._blocking._0.value == 1
    assert inner._scheduled._0.value == 0
    assert _replay_valids(bundle) == [0, 0, 0]

    await bundle.step(3)
    assert inner._blocking._0.value == 1
    assert inner._scheduled._0.value == 0
    assert _replay_valids(bundle) == [0, 0, 0]


@toffee_test.testcase
async def test_l2_hint_releases_only_the_matching_mshr(loadqueue_replay_env: LoadQueueReplayEnv):
    await loadqueue_replay_env.agent.reset()
    bundle = loadqueue_replay_env.agent.bundle
    for lane in range(3):
        getattr(bundle.io._replay, f'_{lane}')._ready.value = False
    bundle.io._tl_d_channel._valid.value = False
    # FreeList's canAllocate outputs are registered; allow one idle cycle after
    # reset before presenting the first enqueue.
    await bundle.step(1)

    l2_miss = IOEnq(
        valid=True,
        robIdx_flag=True,
        robIdx_value=89,
        handledByMSHR=True,
        rep_info_mshr_id=8,
        rep_info_full_fwd=False,
        rep_info_last_beat=True,
        rep_info_causes=[False, False, False, False, True, False,
                         False, False, False, False, False],
    )
    inner = await loadqueue_replay_env.agent.Update_queue(
        [l2_miss, IOEnq(), IOEnq()],
        IORedirect(),
    )

    assert inner._allocated._0.value == 1
    assert inner._scheduled._0.value == 0
    assert inner._blocking._0.value == 1
    assert inner._cause._0.value == 1 << 4
    assert inner._missMSHRId._0.value == 8
    assert inner._dataInLastBeatReg._0.value == 1
    assert inner._s0._loadNormalReplaySelMask.value == 0
    assert bundle.io._replay._0._valid.value == 0

    await loadqueue_replay_env.agent.replay(
        L2Hint(valid=True, sourceId=7, isKeyword=True)
    )
    assert inner._scheduled._0.value == 0
    assert inner._blocking._0.value == 1
    assert bundle.io._replay._0._valid.value == 0

    await loadqueue_replay_env.agent.replay(
        L2Hint(valid=True, sourceId=8, isKeyword=True)
    )
    assert inner._scheduled._0.value == 1
    assert inner._blocking._0.value == 0
    assert bundle.io._replay._0._valid.value == 1
    assert bundle.io._replay._0._bits._mshrid.value == 8
    assert bundle.io._replay._0._bits._uop._robIdx._value.value == 89


@toffee_test.testcase
async def test_tl_refill_is_not_reused_for_a_later_entry(loadqueue_replay_env: LoadQueueReplayEnv):
    await loadqueue_replay_env.agent.reset()
    bundle = loadqueue_replay_env.agent.bundle
    for lane in range(3):
        getattr(bundle.io._replay, f'_{lane}')._ready.value = False
    bundle.io._l2_hint._valid.value = False

    await loadqueue_replay_env.agent.Update_blocking(
        ReadySqPtr(),
        ReadySqPtr(),
        False,
        [StoreAddrIn(), StoreAddrIn()],
        [StoreDataIn(), StoreDataIn()],
        [False] * 56,
        [False] * 56,
        TlbHint(),
        TLChannel(valid=True, mshrid=8),
        False,
        IOldWbPtr(),
        False,
    )

    l2_miss = IOEnq(
        valid=True,
        robIdx_flag=True,
        robIdx_value=91,
        handledByMSHR=True,
        rep_info_mshr_id=8,
        rep_info_full_fwd=False,
        rep_info_last_beat=True,
        rep_info_causes=[False, False, False, False, True, False,
                         False, False, False, False, False],
    )
    inner = await loadqueue_replay_env.agent.Update_queue(
        [l2_miss, IOEnq(), IOEnq()],
        IORedirect(),
    )

    assert inner._allocated._0.value == 1
    assert inner._scheduled._0.value == 0
    assert inner._blocking._0.value == 1
    assert bundle.io._replay._0._valid.value == 0

    await loadqueue_replay_env.agent.Update_blocking(
        ReadySqPtr(),
        ReadySqPtr(),
        False,
        [StoreAddrIn(), StoreAddrIn()],
        [StoreDataIn(), StoreDataIn()],
        [False] * 56,
        [False] * 56,
        TlbHint(),
        TLChannel(valid=True, mshrid=8),
        False,
        IOldWbPtr(),
        False,
    )
    assert inner._blocking._0.value == 0
    await bundle.step(2)
    assert inner._scheduled._0.value == 1
    assert bundle.io._replay._0._valid.value == 1
    assert bundle.io._replay._0._bits._uop._robIdx._value.value == 91


@toffee_test.testcase
async def test_cold_queue(loadqueue_replay_env:LoadQueueReplayEnv):
    await loadqueue_replay_env.agent.reset()
    for i in range(17):
        redirect = IORedirect(valid=True, robIdx_flag=True, robIdx_value=200, level=0)
        enq = [IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=i*3,
                loadWaitStrict=False, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
                vaddr=715691123815, mask=62347, tlbMiss=True, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=4,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=21,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=22, rep_info_last_beat=True,
                rep_info_causes=[True, False, False, False, False, False, False, False, False, False, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=i*3+1,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
                vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=5,
                rep_info_full_fwd=True, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=23,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=24, rep_info_last_beat=True,
                rep_info_causes=[False, True, False, False, False, False, False, False, False, False, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True),
            IOEnq(valid=True, exceptionVec=[False, False, False, False, False, False, False, False],
                ftqPtr_flag=True, ftqPtr_value=12, uopIdx=68, robIdx_flag=True, robIdx_value=i*3+2,
                loadWaitStrict=True, lqIdx_flag=True, lqIdx_value=72, sqIdx_flag=True, sqIdx_value=18,
                vaddr=715691123815, mask=62347, tlbMiss=False, isvec=True, is128bit=True,
                elemIdx=153, alignedType=3, mbIndex=11, reg_offset=13, elemIdxInsideVd=56,
                vecActive=True, isLoadReplay=False, handledByMSHR=False, schedIndex=123, rep_info_mshr_id=8,
                rep_info_full_fwd=False, rep_info_data_inv_sq_idx_flag=True, rep_info_data_inv_sq_idx_value=28,
                rep_info_addr_inv_sq_idx_flag=True, rep_info_addr_inv_sq_idx_value=29, rep_info_last_beat=True,
                rep_info_causes=[False, False, False, False, True, False, False, False, False, False, False],
                rep_info_tlb_id=6, rep_info_tlb_full=True)
        ]
        loadqueue_replay_env.agent.bundle.io._replay._0._ready.value = True
        loadqueue_replay_env.agent.bundle.io._replay._1._ready.value = True
        loadqueue_replay_env.agent.bundle.io._replay._2._ready.value = True
        inner = await loadqueue_replay_env.agent.Update_queue(enq, redirect)
        print(loadqueue_replay_env.agent.bundle.LoadQueueReplay._coldCounter)

@toffee_test.testcase
async def test_random(loadqueue_replay_env: LoadQueueReplayEnv):
    random.seed(os.urandom(128))
    await loadqueue_replay_env.agent.reset()
    for _ in range(2000):
        io_redirect_instance = IORedirect(
            valid=not random.getrandbits(1),
            robIdx_flag=not random.getrandbits(1),
            robIdx_value=random.randint(0, 255),  # 随机生成 0 到 255 之间的值（8 bits）
            level=not random.getrandbits(1)
        )
        io_enq_instance = [
            IOEnq(
                valid=not random.getrandbits(1),
                exceptionVec=[not random.getrandbits(1) for _ in range(8)],  # 随机生成 8 个布尔值
                isRVC=not random.getrandbits(1),
                ftqPtr_flag=not random.getrandbits(1),
                ftqPtr_value=random.randint(0, 63),  # 6 bits
                ftqOffset=random.randint(0, 15),     # 4 bits
                fuOpType=random.randint(0, 511),      # 9 bits
                rfWen=not random.getrandbits(1),
                fpWen=not random.getrandbits(1),
                vpu_vstart=random.randint(0, 255),    # 8 bits
                vpu_veew=random.randint(0, 3),         # 2 bits
                uopIdx=random.randint(0, 127),         # 7 bits
                pdest=random.randint(0, 255),          # 8 bits
                robIdx_flag=not random.getrandbits(1),
                robIdx_value=random.randint(0, 255),   # 8 bits
                storeSetHit=not random.getrandbits(1),
                waitForRobIdx_flag=not random.getrandbits(1),
                waitForRobIdx_value=random.randint(0, 255),  # 8 bits
                loadWaitBit=not random.getrandbits(1),
                loadWaitStrict=not random.getrandbits(1),
                lqIdx_flag=not random.getrandbits(1),
                lqIdx_value=random.randint(0, 127),    # 7 bits
                sqIdx_flag=not random.getrandbits(1),
                sqIdx_value=random.randint(0, 63),      # 6 bits
                vaddr=random.randint(0, 1125899906842623),  # 50 bits
                mask=random.randint(0, 65535),           # 16 bits
                tlbMiss=not random.getrandbits(1),
                isvec=not random.getrandbits(1),
                is128bit=not random.getrandbits(1),
                elemIdx=random.randint(0, 255),           # 8 bits
                alignedType=random.randint(0, 7),         # 3 bits
                mbIndex=random.randint(0, 15),            # 4 bits
                reg_offset=random.randint(0, 15),         # 4 bits
                elemIdxInsideVd=random.randint(0, 255),   # 8 bits
                vecActive=not random.getrandbits(1),
                isLoadReplay=not random.getrandbits(1),
                handledByMSHR=not random.getrandbits(1),
                schedIndex=random.randint(0, 127),        # 7 bits
                rep_info_mshr_id=random.randint(0, 15),   # 4 bits
                rep_info_full_fwd=not random.getrandbits(1),
                rep_info_data_inv_sq_idx_flag=not random.getrandbits(1),
                rep_info_data_inv_sq_idx_value=random.randint(0, 63),  # 6 bits
                rep_info_addr_inv_sq_idx_flag=not random.getrandbits(1),
                rep_info_addr_inv_sq_idx_value=random.randint(0, 63),  # 6 bits
                rep_info_last_beat=not random.getrandbits(1),
                rep_info_causes=[not random.getrandbits(1) for _ in range(11)],
                rep_info_tlb_id=random.randint(0, 15),          # 4 bits
                rep_info_tlb_full=not random.getrandbits(1)
            ) for i in range(3)
        ]
        store_addr_in_instance = [
                StoreAddrIn(
                valid=not random.getrandbits(1),
                sqIdx_flag=not random.getrandbits(1),
                sqIdx_value=random.randint(0, 63),
                miss=not random.getrandbits(1)
            ) for i in range(2)
        ]
        store_data_in_instance = [
            StoreDataIn(
                valid=not random.getrandbits(1),
                sqIdx_flag=not random.getrandbits(1),
                sqIdx_value=random.randint(0, 63)
            ) for i in range(2)
        ]
        tl_channel_instance = TLChannel(
            valid=not random.getrandbits(1),
            mshrid=random.randint(0, 15)
        )
        stDataReadySqPtr = ReadySqPtr(
            flag=not random.getrandbits(1),
            value=random.randint(0, 63)
        )
        stAddrReadySqPtr = ReadySqPtr(
            flag=not random.getrandbits(1),
            value=random.randint(0, 63)
        )
        ioldwbptr_instance = IOldWbPtr(
            flag=not random.getrandbits(1),
            value=random.randint(0, 63)
        )
        l2_hint_instance = L2Hint(
            valid=not random.getrandbits(1),
            sourceId=random.randint(0, 15),
            isKeyword=not random.getrandbits(1)
        )
        tlb_hint_instance = TlbHint(
            valid=not random.getrandbits(1),
            id=random.randint(0, 15),
            replay_all=not random.getrandbits(1)
        )
        sqEmpty = not random.getrandbits(1)
        stAddrReadyVec = [not random.getrandbits(1) for i in range(56)]
        stDataReadyVec = [not random.getrandbits(1) for i in range(56)]
        rarFull = not random.getrandbits(1)
        rawFull = not random.getrandbits(1)
        async with Executor() as exec:
                exec(loadqueue_replay_env.agent.Update_queue(io_enq_instance, io_redirect_instance))
                exec(loadqueue_replay_env.agent.Update_blocking(stDataReadySqPtr, stAddrReadySqPtr, sqEmpty, store_addr_in_instance,
                                                                store_data_in_instance, stAddrReadyVec, stDataReadyVec, tlb_hint_instance,
                                                                tl_channel_instance, rarFull, ioldwbptr_instance, rawFull))
                exec(loadqueue_replay_env.agent.replay(l2_hint_instance))

@toffee_test.fixture
async def loadqueue_replay_env(toffee_request: toffee_test.ToffeeRequest):
    import asyncio
    dut = toffee_request.create_dut(DUTLoadQueueReplay, "clock")
    env = LoadQueueReplayEnv(dut)
    env.agent.bundle.set_write_mode_as_imme()
    _drive_replay_inputs_idle(env.agent.bundle)
    env.agent.bundle.reset.value = True
    toffee.start_clock(dut)
    toffee_request.add_cov_groups(init_replay_funcov(env))

    yield env

    cur_loop = asyncio.get_event_loop()
    for task in asyncio.all_tasks(cur_loop):
        if task.get_name() == "__clock_loop":
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                break
