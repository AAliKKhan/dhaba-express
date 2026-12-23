"""Register and log in. Passwords are stored only as Argon2 hashes."""
import logging
import sqlite3

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from dhaba.database import connect
from dhaba.errors import DhabaError, LoginFailed, UsernameTaken
from dhaba.models import User

logger = logging.getLogger(__name__)
hasher = PasswordHasher()


def register(username: str, password: str) -> User:
    if len(password) < 8:
        raise DhabaError("Password must be at least 8 characters")
    password_hash = hasher.hash(password)
    try:
        with connect() as db:
            cursor = db.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, password_hash),
            )
            user_id = cursor.lastrowid
    except sqlite3.IntegrityError as error:
        raise UsernameTaken(username) from error
    logger.info("New user registered: %s", username)
    return User(id=user_id, username=username)


def login(username: str, password: str) -> User:
    with connect() as db:
        row = db.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    if row is None:
        raise LoginFailed()
    try:
        hasher.verify(row["password_hash"], password)
    except VerifyMismatchError as error:
        raise LoginFailed() from error
    return User(id=row["id"], username=row["username"])
