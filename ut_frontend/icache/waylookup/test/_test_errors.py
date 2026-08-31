from collections.abc import Callable, Iterator
from contextlib import contextmanager


@contextmanager
def log_and_reraise(log: Callable[[str], None], context: str) -> Iterator[None]:
    """Add test-step context without converting failures into a passing test."""
    try:
        yield
    except Exception as error:
        log(f"✗ {context}: {error}")
        raise
