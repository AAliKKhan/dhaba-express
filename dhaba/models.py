"""The shapes of our data."""
from dataclasses import dataclass


@dataclass
class User:
    id: int
    username: str


@dataclass
class Dish:
    name: str
    price: int
    cook_seconds: float


@dataclass
class Order:
    id: int
    user_id: int
    dish: str
    quantity: int
    total: int
    status: str = "placed"  # placed, paid, cooked, delivered or failed
