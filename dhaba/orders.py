"""Read the menu, place orders and change their status."""
import logging
import sqlite3
from collections.abc import Iterator

from dhaba.database import connect
from dhaba.errors import BadOrder
from dhaba.models import Dish, Order, User

logger = logging.getLogger(__name__)


def _row_to_order(row: sqlite3.Row) -> Order:
    return Order(
        id=row["id"],
        user_id=row["user_id"],
        dish=row["dish"],
        quantity=row["quantity"],
        total=row["total"],
        status=row["status"],
    )


def get_menu() -> dict[str, Dish]:
    with connect() as db:
        rows = db.execute(
            "SELECT name, price, cook_seconds FROM menu"
        ).fetchall()
    return {
        row["name"]: Dish(row["name"], row["price"], row["cook_seconds"])
        for row in rows
    }


def place_order(user: User, dish_name: str, quantity: int = 1) -> Order:
    menu = get_menu()
    if dish_name not in menu:
        raise BadOrder(f"We do not sell {dish_name}")
    if not 1 <= quantity <= 20:
        raise BadOrder("Quantity must be from 1 to 20")
    total = menu[dish_name].price * quantity
    with connect() as db:
        cursor = db.execute(
            "INSERT INTO orders (user_id, dish, quantity, total)"
            " VALUES (?, ?, ?, ?)",
            (user.id, dish_name, quantity, total),
        )
        new_id = cursor.lastrowid
    logger.info("Order %s: %s x %s", new_id, quantity, dish_name)
    return Order(new_id, user.id, dish_name, quantity, total)


def cancel_order(user: User, order_id: int) -> Order:
    """Cancel one of this user's orders, but only while it is unpaid."""
    with connect() as db:
        row = db.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,),
        ).fetchone()
    if row is None or row["user_id"] != user.id:
        # Same message for unknown and not-owned: do not reveal other users' ids.
        raise BadOrder(f"Order {order_id} does not exist")
    order = _row_to_order(row)
    if order.status != "placed":
        raise BadOrder("Only unpaid orders can be cancelled")
    set_status(order, "cancelled")
    return order


def orders_of(user: User) -> list[Order]:
    """Only this user's orders. Never show someone else's."""
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY id",
            (user.id,),
        ).fetchall()
    return [_row_to_order(row) for row in rows]


def orders_with_status(status: str) -> list[Order]:
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM orders WHERE status = ? ORDER BY id",
            (status,),
        ).fetchall()
    return [_row_to_order(row) for row in rows]


def set_status(order: Order, status: str) -> None:
    with connect() as db:
        db.execute(
            "UPDATE orders SET status = ? WHERE id = ?",
            (status, order.id),
        )
    order.status = status
    logger.info("Order %s -> %s", order.id, status)


def all_orders() -> Iterator[Order]:
    """Give one order at a time, so a big table does not fill the memory."""
    with connect() as db:
        for row in db.execute("SELECT * FROM orders ORDER BY id"):
            yield _row_to_order(row)
