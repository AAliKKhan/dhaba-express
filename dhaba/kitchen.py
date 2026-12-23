"""Pay, cook and deliver many orders at the same time."""
import asyncio
import logging

import httpx2

from dhaba import config
from dhaba.decorators import async_timer
from dhaba.errors import PaymentFailed
from dhaba.models import Dish, Order
from dhaba.orders import get_menu, orders_with_status, set_status
from dhaba.services import delivery_minutes, take_payment

logger = logging.getLogger(__name__)


async def process_order(
    order: Order, dish: Dish, stoves: asyncio.Semaphore
) -> None:
    """Take one order from placed to delivered, or to failed."""
    # TODO: take the payment. If it fails: log, set "failed" and return
    # TODO: set "paid", wait for a stove, cook, set "cooked"
    # TODO: wait 0.2 seconds for the rider, set "delivered"
    raise NotImplementedError


@async_timer
async def process_all() -> tuple[list[Order], int]:
    """Process every waiting order. Return the orders and delivery time."""
    # TODO: get the "placed" orders and the menu
    # TODO: make one Semaphore(config.STOVES) and one httpx2 client
    # TODO: in a TaskGroup: start delivery_minutes and every process_order
    # TODO: return (orders, minutes)
    raise NotImplementedError
