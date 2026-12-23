"""The screen: read a command, run it, show the answer."""
import asyncio
import logging
from getpass import getpass

from dhaba import accounts, orders
from dhaba.database import create_tables
from dhaba.decorators import COMMANDS, command
from dhaba.errors import BadOrder, DhabaError, LoginRequired
from dhaba.kitchen import process_all
from dhaba.logs import setup_logging
from dhaba.models import User
from dhaba.report import build_report, save_report

logger = logging.getLogger(__name__)


class Session:
    """Remembers who is logged in."""

    def __init__(self):
        self.user: User | None = None

    def require_user(self) -> User:
        if self.user is None:
            raise LoginRequired()
        return self.user


@command("register")
async def register(session: Session, username: str) -> str:
    password = await asyncio.to_thread(getpass, "Password: ")
    # Hashing is slow on purpose, so run it in a thread
    session.user = await asyncio.to_thread(accounts.register, username, password)
    return f"Welcome, {username}!"


@command("login")
async def login(session: Session, username: str) -> str:
    password = await asyncio.to_thread(getpass, "Password: ")
    session.user = await asyncio.to_thread(accounts.login, username, password)
    return f"Welcome back, {username}!"


@command("menu")
async def menu(session: Session) -> str:
    dishes = orders.get_menu().values()
    return "\n".join(f"{d.name:<10} Rs {d.price}" for d in dishes)


@command("order")
async def order(session: Session, dish: str, quantity: str = "1") -> str:
    user = session.require_user()
    if not quantity.isdigit():
        raise BadOrder("Quantity must be a number")
    new = orders.place_order(user, dish, int(quantity))
    return f"Order {new.id}: {new.quantity} x {new.dish}, Rs {new.total}"


@command("my-orders")
async def my_orders(session: Session) -> str:
    user = session.require_user()
    user_orders = orders.orders_of(user)
    if not user_orders:
        return "No orders yet."
    return "\n".join(
        f"{o.quantity} x {o.dish} - Rs {o.total} [{o.status}]"
        for o in user_orders
    )


@command("cancel")
async def cancel(session: Session, order_id: str) -> str:
    user = session.require_user()
    if not order_id.isdigit():
        raise BadOrder("Order id must be a number")
    order = orders.cancel_order(user, int(order_id))
    return f"Order {order.id} cancelled"


@command("cook")
async def cook(session: Session) -> str:
    session.require_user()
    done, minutes = await process_all()
    lines = [f"Order {o.id} {o.dish}: {o.status}" for o in done]
    lines.append(f"Delivery time today: {minutes} minutes")
    return "\n".join(lines)


@command("report")
async def report(session: Session) -> str:
    session.require_user()
    data = build_report(orders.all_orders())
    save_report(data)
    return (
        f"orders: {data['orders']}\n"
        f"by_status: {data['by_status']}\n"
        f"revenue: {data['revenue']}\n"
        f"best_seller: {data['best_seller']}"
    )


async def handle(session: Session, line: str) -> str:
    """Find the command, run it and turn errors into friendly messages."""
    name, *args = line.split()
    if name not in COMMANDS:
        return "Commands: " + ", ".join(COMMANDS) + ", quit"
    try:
        return await COMMANDS[name](session, *args)
    except DhabaError as error:
        return f"Sorry: {error}"
    except TypeError:
        logger.exception("Bad arguments for %s", name)
        return f"Please check what you typed after {name}"
    except Exception:
        logger.exception("Unexpected error in %s", name)
        return "Something went wrong. The details are in the log file."


async def run() -> None:
    setup_logging()
    create_tables()
    session = Session()
    print("Dhaba Express. Type help to see the commands.")
    while True:
        line = (await asyncio.to_thread(input, "> ")).strip()
        if line == "quit":
            break
        if line:
            print(await handle(session, line))
