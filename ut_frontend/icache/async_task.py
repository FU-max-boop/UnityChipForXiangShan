import asyncio


async def cancel_and_await(task: asyncio.Task) -> None:
    """Stop a background task without hiding failures from its coroutine."""
    if not task.done():
        task.cancel()

    # Unlike awaiting the task directly (or through shield), wait() preserves
    # cancellation of this caller when the child is cancelled in the same turn.
    await asyncio.wait({task})
    if not task.cancelled():
        task.result()
