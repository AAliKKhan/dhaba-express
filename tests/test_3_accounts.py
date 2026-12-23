import pytest

from dhaba import accounts
from dhaba.database import connect
from dhaba.errors import DhabaError, LoginFailed, UsernameTaken


def test_register_then_login():
    user = accounts.register("sara", "chai-lover-99")
    assert accounts.login("sara", "chai-lover-99") == user


def test_password_is_not_stored():
    accounts.register("sara", "chai-lover-99")
    with connect() as db:
        saved = db.execute("SELECT password_hash FROM users").fetchone()[0]
    assert "chai-lover-99" not in saved
    assert saved.startswith("$argon2id$")


def test_wrong_password_and_unknown_user_look_the_same():
    accounts.register("sara", "chai-lover-99")
    with pytest.raises(LoginFailed) as wrong_password:
        accounts.login("sara", "wrong-guess")
    with pytest.raises(LoginFailed) as unknown_user:
        accounts.login("nobody", "wrong-guess")
    assert str(wrong_password.value) == str(unknown_user.value)


def test_name_can_be_used_once():
    accounts.register("sara", "chai-lover-99")
    with pytest.raises(UsernameTaken):
        accounts.register("sara", "another-pass")


def test_short_password_is_refused():
    with pytest.raises(DhabaError):
        accounts.register("sara", "123")


def test_sql_injection_does_not_work():
    accounts.register("sara", "chai-lover-99")
    with pytest.raises(LoginFailed):
        accounts.login("x' OR '1'='1", "chai-lover-99")
