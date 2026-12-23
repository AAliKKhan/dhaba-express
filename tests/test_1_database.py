import pytest

from dhaba.database import connect


def test_menu_is_ready():
    with connect() as db:
        names = {row["name"] for row in db.execute("SELECT name FROM menu")}
    assert names == {"chai", "naan", "karahi", "biryani"}


def test_changes_are_saved():
    with connect() as db:
        db.execute("INSERT INTO menu VALUES ('lassi', 150, 1)")
    with connect() as db:
        row = db.execute("SELECT price FROM menu WHERE name = 'lassi'").fetchone()
    assert row["price"] == 150


def test_an_error_undoes_the_changes():
    with pytest.raises(ValueError):
        with connect() as db:
            db.execute("DELETE FROM menu")
            raise ValueError("something broke")
    with connect() as db:
        assert db.execute("SELECT COUNT(*) FROM menu").fetchone()[0] == 4


def test_connection_is_closed():
    with connect() as db:
        pass
    with pytest.raises(Exception, match="closed"):
        db.execute("SELECT 1")
