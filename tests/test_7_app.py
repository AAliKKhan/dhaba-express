import asyncio
import json

from dhaba import accounts, app, orders
from dhaba.report import build_report, save_report


def send(session, line):
    return asyncio.run(app.handle(session, line))


def test_ordering_needs_a_login():
    assert "log in" in send(app.Session(), "order chai 2")


def test_order_from_the_screen():
    session = app.Session()
    session.user = accounts.register("sara", "chai-lover-99")
    assert "Rs 160" in send(session, "order chai 2")
    assert "2 x chai" in send(session, "my-orders")


def test_wrong_input_never_crashes_the_app():
    session = app.Session()
    session.user = accounts.register("sara", "chai-lover-99")
    for line in ["order", "order chai many", "order pizza", "dance", "menu a b"]:
        assert isinstance(send(session, line), str)


def test_report_counts_only_delivered_money(tmp_path):
    sara = accounts.register("sara", "chai-lover-99")
    orders.set_status(orders.place_order(sara, "chai", 2), "delivered")
    orders.set_status(orders.place_order(sara, "karahi"), "failed")
    report = build_report(orders.all_orders())
    assert report["orders"] == 2
    assert report["revenue"] == 160
    assert report["best_seller"] == "chai"
    save_report(report, str(tmp_path / "r.json"))
    assert json.loads((tmp_path / "r.json").read_text()) == report
