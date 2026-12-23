"""Three decorators that the rest of the program uses."""
import logging
import time
from functools import wraps

logger = logging.getLogger(__name__)

COMMANDS: dict = {}


def command(name: str):
    """Save a function under a command name, like @app.get saves a path."""
    # TODO: write a decorator that saves func in COMMANDS[name] and returns func
    raise NotImplementedError


def async_timer(func):
    """Log how long an async function takes."""
    # TODO: like @timer, but the wrapper is async def and awaits func
    # TODO: log "<name> took <seconds>s", even when func fails
    raise NotImplementedError


def retry(times: int, on: type[Exception]):
    """Run an async function again if it fails with the given error."""
    # TODO: try func up to `times` times, but only for the error type `on`
    # TODO: log a warning for each failure
    # TODO: after the last try, raise the error again
    raise NotImplementedError
