import asyncio

import pytest

from dhaba import accounts, app, kitchen, orders, services
from dhaba.errors import BadOrder
from dhaba.report import build_report


@pytest.fixture
def sara():
    return accounts.register("sara", "chai-lover-99")


def send(session, line):
    return asyncio.run(app.handle(session, line))


def logged_in(user):
    session = app.Session()
    session.user = user
    return session


def test_cancel_unpaid_order(sara):
    order = orders.place_order(sara, "chai")
    cancelled = orders.cancel_order(sara, order.id)
    assert cancelled.status == "cancelled"
    assert orders.orders_of(sara)[0].status == "cancelled"


def test_cancelled_order_is_not_cooked(sara, monkeypatch):
    async def always_30(client):
        return 30

    async def good_payment(order):
        await asyncio.sleep(0)

    monkeypatch.setattr(kitchen, "delivery_minutes", always_30)
    monkeypatch.setattr(services, "call_payment_company", good_payment)

    kept = orders.place_order(sara, "chai")
    dropped = orders.place_order(sara, "chai", 2)
    orders.cancel_order(sara, dropped.id)

    done, _ = asyncio.run(kitchen.process_all())

    assert [o.id for o in done] == [kept.id]
    assert orders.orders_of(sara)[0].status == "delivered"
    assert orders.orders_of(sara)[1].status == "cancelled"


def test_paid_order_cannot_be_cancelled(sara):
    order = orders.place_order(sara, "chai")
    orders.set_status(order, "paid")
    with pytest.raises(BadOrder):
        orders.cancel_order(sara, order.id)
    assert orders.orders_of(sara)[0].status == "paid"


def test_other_user_order_cannot_be_cancelled(sara):
    ali = accounts.register("ali", "naan-lover-99")
    order = orders.place_order(sara, "chai")
    with pytest.raises(BadOrder):
        orders.cancel_order(ali, order.id)
    assert orders.orders_of(sara)[0].status == "placed"


def test_unknown_or_bad_id_is_refused(sara):
    with pytest.raises(BadOrder):
        orders.cancel_order(sara, 999)
    with pytest.raises(BadOrder):
        orders.cancel_order(sara, 0)


def test_cancel_command_from_screen(sara):
    session = logged_in(sara)
    assert "Rs 80" in send(session, "order chai")
    assert send(session, "cancel 1") == "Order 1 cancelled"
    assert "cancelled" in send(session, "my-orders")


def test_cancel_needs_login_and_valid_id(sara):
    assert "log in" in send(app.Session(), "cancel 1")
    session = logged_in(sara)
    assert send(session, "cancel").startswith("Please check")
    assert send(session, "cancel abc").startswith("Sorry:")
    assert send(session, "cancel 42").startswith("Sorry:")


def test_report_excludes_cancelled_orders(sara):
    kept = orders.place_order(sara, "chai", 2)
    orders.set_status(kept, "delivered")
    dropped = orders.place_order(sara, "karahi")
    orders.cancel_order(sara, dropped.id)

    report = build_report(orders.all_orders())

    assert report["orders"] == 2
    assert report["revenue"] == 160
    assert report["best_seller"] == "chai"
    assert report["by_status"] == {"delivered": 1, "cancelled": 1}
