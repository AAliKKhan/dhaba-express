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
    # TODO: refuse passwords shorter than 8 characters (DhabaError)
    # TODO: save the username and the Argon2 hash with ? placeholders
    # TODO: turn sqlite3.IntegrityError into UsernameTaken
    # TODO: return a User
    raise NotImplementedError


def login(username: str, password: str) -> User:
    # TODO: find the user by name with a ? placeholder
    # TODO: unknown user or wrong password: raise the same LoginFailed
    # TODO: return a User
    raise NotImplementedError
