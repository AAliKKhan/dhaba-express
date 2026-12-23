import asyncio
import logging

import pytest

from dhaba.decorators import COMMANDS, async_timer, command, retry


def test_command_saves_the_function():
    @command("test-hello")
    def hello():
        return "hi"

    assert COMMANDS.pop("test-hello") is hello
    assert hello() == "hi"


def test_timer_keeps_name_and_result(caplog):
    @async_timer
    async def add(a, b):
        return a + b

    with caplog.at_level(logging.INFO):
        assert asyncio.run(add(2, b=3)) == 5
    assert add.__name__ == "add"
    assert "add took" in caplog.text


def test_retry_stops_after_a_success():
    tries = []

    @retry(times=3, on=ValueError)
    async def works_second_time():
        tries.append(1)
        if len(tries) < 2:
            raise ValueError
        return "ok"

    assert asyncio.run(works_second_time()) == "ok"
    assert len(tries) == 2


def test_retry_gives_up():
    tries = []

    @retry(times=3, on=ValueError)
    async def never_works():
        tries.append(1)
        raise ValueError

    with pytest.raises(ValueError):
        asyncio.run(never_works())
    assert len(tries) == 3


def test_retry_ignores_other_errors():
    tries = []

    @retry(times=3, on=ValueError)
    async def has_a_bug():
        tries.append(1)
        raise KeyError

    with pytest.raises(KeyError):
        asyncio.run(has_a_bug())
    assert len(tries) == 1
