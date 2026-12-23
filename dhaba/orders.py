"""Read the menu, place orders and change their status."""
import logging
from collections.abc import Iterator

from dhaba.database import connect
from dhaba.errors import BadOrder
from dhaba.models import Dish, Order, User

logger = logging.getLogger(__name__)


def get_menu() -> dict[str, Dish]:
    # TODO: return {name: Dish} for every row in the menu table
    raise NotImplementedError


def place_order(user: User, dish_name: str, quantity: int = 1) -> Order:
    # TODO: check that the dish exists and quantity is 1 to 20 (BadOrder)
    # TODO: total = price * quantity
    # TODO: insert it, log it and return an Order
    raise NotImplementedError


def orders_of(user: User) -> list[Order]:
    """Only this user's orders. Never show someone else's."""
    # TODO: return only this user's orders
    raise NotImplementedError


def orders_with_status(status: str) -> list[Order]:
    # TODO: return all orders that have this status
    raise NotImplementedError


def set_status(order: Order, status: str) -> None:
    # TODO: change order.status and the database row, then log it
    raise NotImplementedError


def all_orders() -> Iterator[Order]:
    """Give one order at a time, so a big table does not fill the memory."""
    # TODO: yield one Order at a time
    raise NotImplementedError
