"""Turn all orders into one summary."""
import json
from collections import Counter
from collections.abc import Iterable

from dhaba.models import Order


def build_report(orders: Iterable[Order]) -> dict:
    items = list(orders)
    by_status = dict(Counter(order.status for order in items))
    delivered = [order for order in items if order.status == "delivered"]
    revenue = sum(order.total for order in delivered)
    sold = Counter()
    for order in delivered:
        sold[order.dish] += order.quantity
    best_seller = sold.most_common(1)[0][0] if sold else None
    return {
        "orders": len(items),
        "by_status": by_status,
        "revenue": revenue,
        "best_seller": best_seller,
    }


def save_report(report: dict, path: str = "report.json") -> None:
    with open(path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)
