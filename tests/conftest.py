import pytest

from dhaba import config
from dhaba.database import create_tables


@pytest.fixture(autouse=True)
def fresh_database(tmp_path, monkeypatch):
    """Every test gets its own empty database."""
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path / "test.db"))
    create_tables()
