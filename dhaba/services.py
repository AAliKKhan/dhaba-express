"""The outside world: a payment company and a weather API."""
import asyncio
import logging
import random

import httpx2

from dhaba import config
from dhaba.decorators import retry
from dhaba.errors import PaymentFailed
from dhaba.models import Order

logger = logging.getLogger(__name__)
KARACHI = {"latitude": 24.86, "longitude": 67.01, "current": "precipitation"}


async def call_payment_company(order: Order) -> None:
    """A pretend payment company. Sometimes it is slow, sometimes it fails."""
    luck = random.random()
    await asyncio.sleep(5 if luck < 0.1 else 0.3)
    if luck > 0.8:
        raise ConnectionError("payment company did not answer")


@retry(times=3, on=PaymentFailed)
async def take_payment(order: Order) -> None:
    try:
        async with asyncio.timeout(config.PAYMENT_TIMEOUT):
            await call_payment_company(order)
    except (TimeoutError, ConnectionError) as error:
        raise PaymentFailed(order.id) from error


async def delivery_minutes(client: httpx2.AsyncClient) -> int:
    """30 minutes, or 50 when it rains. The weather must never stop us."""
    try:
        response = await client.get(config.WEATHER_URL, params=KARACHI)
        response.raise_for_status()
        precipitation = response.json()["current"]["precipitation"]
    except Exception as error:
        logger.warning("Weather unavailable, using 30 minutes: %s", error)
        return 30
    return 50 if precipitation > 0 else 30
