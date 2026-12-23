"""Three decorators that the rest of the program uses."""
import logging
import time
from functools import wraps

logger = logging.getLogger(__name__)

COMMANDS: dict = {}


def command(name: str):
    """Save a function under a command name, like @app.get saves a path."""

    def decorator(func):
        COMMANDS[name] = func
        return func

    return decorator


def async_timer(func):
    """Log how long an async function takes."""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return await func(*args, **kwargs)
        finally:
            took = time.perf_counter() - start
            logger.info("%s took %.3fs", func.__name__, took)

    return wrapper


def retry(times: int, on: type[Exception]):
    """Run an async function again if it fails with the given error."""

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return await func(*args, **kwargs)
                except on as error:
                    logger.warning(
                        "%s failed (attempt %s/%s): %s",
                        func.__name__, attempt, times, error,
                    )
                    if attempt == times:
                        raise

        return wrapper

    return decorator
