"""Turn all orders into one summary."""
import json
from collections import Counter
from collections.abc import Iterable

from dhaba.models import Order


def build_report(orders: Iterable[Order]) -> dict:
    # TODO: count orders by status
    # TODO: add up revenue and dishes from delivered orders only
    # TODO: return orders, by_status, revenue and best_seller (None if nothing sold)
    raise NotImplementedError


def save_report(report: dict, path: str = "report.json") -> None:
    # TODO: write the report as JSON, using with
    raise NotImplementedError
