import asyncio

import pytest

from ut_frontend.icache.async_task import cancel_and_await


def test_cancel_and_await_accepts_normal_completion():
    async def scenario():
        task = asyncio.create_task(asyncio.sleep(0))
        await task

        await cancel_and_await(task)

        assert task.done()
        assert not task.cancelled()

    asyncio.run(scenario())


def test_cancel_and_await_ignores_expected_cancellation():
    async def scenario():
        started = asyncio.Event()

        async def monitor():
            started.set()
            await asyncio.Event().wait()

        task = asyncio.create_task(monitor())
        await started.wait()

        await cancel_and_await(task)

        assert task.cancelled()

    asyncio.run(scenario())


def test_cancel_and_await_does_not_hide_caller_cancellation():
    async def scenario():
        started = asyncio.Event()
        cancellation_seen = asyncio.Event()

        async def monitor():
            started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                cancellation_seen.set()
                await asyncio.Event().wait()

        task = asyncio.create_task(monitor())
        await started.wait()
        cleanup = asyncio.create_task(cancel_and_await(task))
        await cancellation_seen.wait()

        cleanup.cancel()
        with pytest.raises(asyncio.CancelledError):
            await cleanup

        task.cancel()
        await asyncio.gather(task, return_exceptions=True)

    asyncio.run(scenario())


def test_cancel_and_await_preserves_caller_cancel_when_child_also_cancels():
    async def scenario():
        caller = asyncio.current_task()
        started = asyncio.Event()

        async def monitor():
            started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                caller.cancel()
                raise

        task = asyncio.create_task(monitor())
        await started.wait()

        with pytest.raises(asyncio.CancelledError):
            await cancel_and_await(task)

        assert task.cancelled()

    asyncio.run(scenario())


def test_cancel_and_await_rethrows_failure_after_return_exceptions_gather():
    async def scenario():
        started = asyncio.Event()

        async def monitor():
            started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                raise RuntimeError("timing coverage monitor failed")

        task = asyncio.create_task(monitor())
        await started.wait()

        # toffee-test cancels and gathers every remaining task before fixture
        # teardown, using return_exceptions=True.
        task.cancel()
        result = await asyncio.gather(task, return_exceptions=True)
        assert isinstance(result[0], RuntimeError)

        # Awaiting the retained task in fixture teardown must still fail pytest.
        with pytest.raises(RuntimeError, match="timing coverage monitor failed"):
            await cancel_and_await(task)

    asyncio.run(scenario())
