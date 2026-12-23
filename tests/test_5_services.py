import asyncio

import httpx2
import pytest

from dhaba import config, services
from dhaba.errors import PaymentFailed
from dhaba.models import Order

ORDER = Order(1, 1, "chai", 1, 80)


def set_payment(monkeypatch, func):
    monkeypatch.setattr(services, "call_payment_company", func)


def test_payment_is_tried_three_times(monkeypatch):
    tries = []

    async def always_fails(order):
        tries.append(order.id)
        raise ConnectionError

    set_payment(monkeypatch, always_fails)
    with pytest.raises(PaymentFailed):
        asyncio.run(services.take_payment(ORDER))
    assert len(tries) == 3


def test_slow_payment_times_out(monkeypatch):
    async def very_slow(order):
        await asyncio.sleep(10)

    set_payment(monkeypatch, very_slow)
    monkeypatch.setattr(config, "PAYMENT_TIMEOUT", 0.05)
    with pytest.raises(PaymentFailed):
        asyncio.run(services.take_payment(ORDER))


@pytest.mark.parametrize(
    "status, body, minutes",
    [
        (200, {"current": {"precipitation": 0}}, 30),
        (200, {"current": {"precipitation": 2.5}}, 50),
        (500, {}, 30),
        (200, {"surprise": True}, 30),
    ],
)
def test_weather_changes_delivery_time(status, body, minutes):
    fake = httpx2.MockTransport(lambda request: httpx2.Response(status, json=body))

    async def ask():
        async with httpx2.AsyncClient(transport=fake) as client:
            return await services.delivery_minutes(client)

    assert asyncio.run(ask()) == minutes
