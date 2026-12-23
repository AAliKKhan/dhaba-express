import asyncio
import time

import pytest

from dhaba import accounts, config, kitchen, orders, services


@pytest.fixture
def sara():
    return accounts.register("sara", "chai-lover-99")


@pytest.fixture(autouse=True)
def no_internet(monkeypatch):
    async def always_30(client):
        return 30

    monkeypatch.setattr(kitchen, "delivery_minutes", always_30)


def set_payment(monkeypatch, func):
    monkeypatch.setattr(services, "call_payment_company", func)


async def good_payment(order):
    await asyncio.sleep(0)


def test_all_orders_are_delivered(sara, monkeypatch):
    set_payment(monkeypatch, good_payment)
    for _ in range(3):
        orders.place_order(sara, "chai")
    done, minutes = asyncio.run(kitchen.process_all())
    assert [o.status for o in done] == ["delivered"] * 3
    assert minutes == 30


def test_only_two_stoves_work_at_once(sara, monkeypatch):
    set_payment(monkeypatch, good_payment)
    monkeypatch.setattr(config, "STOVES", 2)
    for _ in range(4):
        orders.place_order(sara, "chai")  # 0.5 seconds each
    start = time.perf_counter()
    asyncio.run(kitchen.process_all())
    took = time.perf_counter() - start
    assert 1.1 < took < 1.9  # two rounds, not one and not four


def test_one_failed_payment_does_not_stop_the_others(sara, monkeypatch):
    async def fails_for_first(order):
        if order.id == 1:
            raise ConnectionError

    set_payment(monkeypatch, fails_for_first)
    orders.place_order(sara, "chai")
    orders.place_order(sara, "naan")
    asyncio.run(kitchen.process_all())
    assert [o.status for o in orders.orders_of(sara)] == ["failed", "delivered"]
