# 001 — Database Connection

**Milestone:** 1 of 7
**Status:** Approved
**Test gate:** `uv run pytest tests/test_1_database.py`
**Constitution refs:** §1 Tests, §3 Fail Politely/Resource boundaries, §5 Modular

## 1. Purpose

Provide the single safe way for the whole application to talk to SQLite: `connect()` in `dhaba/database.py`.
Every query in `accounts.py`, `orders.py`, and every TODO milestone depends on it being transactional and leak-free.

## 2. Glossary

| Term | Meaning |
|---|---|
| Context manager | Object used with `with`, guaranteeing cleanup |
| `sqlite3.Row` | Row factory allowing `row["column"]` access |
| Commit / Rollback | Persist changes / undo uncommitted changes |

## 3. User Scenarios & Acceptance Criteria

### 3.1 The menu is ready after tables are created
- **Given** a fresh database created by `create_tables()`
- **When** I query `SELECT name FROM menu` through `connect()`
- **Then** rows are accessible by column name (`row["name"]`) and the names are `{chai, naan, karahi, biryani}`
- **Verified by:** `test_menu_is_ready`

### 3.2 Successful block is saved
- **Given** an insert inside `with connect() as db`
- **When** the block ends without error
- **Then** a new connection sees the inserted row (`lassi`, 150)
- **Verified by:** `test_changes_are_saved`

### 3.3 An error inside the block undoes everything
- **Given** a block that executes `DELETE FROM menu` and then raises `ValueError`
- **When** the error leaves the block
- **Then** the `ValueError` propagates unchanged and all 4 menu rows still exist
- **Verified by:** `test_an_error_undoes_the_changes`

### 3.4 Connection is always closed
- **Given** a finished `with connect() as db` block (success or failure)
- **When** I try to use `db` afterwards
- **Then** SQLite raises an error matching `closed`
- **Verified by:** `test_connection_is_closed`

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | `connect()` is a `@contextmanager` yielding `sqlite3.Connection` opened on `config.DB_PATH`. | MUST |
| FR-002 | `config.DB_PATH` is read at call time (module attribute lookup) so tests can monkeypatch it. | MUST |
| FR-003 | `db.row_factory = sqlite3.Row` is set before yielding. | MUST |
| FR-004 | On normal exit: `db.commit()`. | MUST |
| FR-005 | On any exception inside the block: `db.rollback()` then re-raise the original exception unchanged. | MUST |
| FR-006 | In `finally`: `db.close()` always runs. | MUST |
| FR-007 | Type hint: `def connect() -> Iterator[sqlite3.Connection]`. | MUST |

## 5. Non-Functional Requirements

- **Resource safety:** no leaked connections under any path.
- **Error fidelity:** never swallow the caller's exception.
- **Simplicity:** no extra helper layers, no new dependencies, readable by a beginner.
- **Logging:** no logging required in this milestone.

## 6. Out of Scope

- Creating tables and seeding the menu (`create_tables()` is already provided).
- Any SQL for accounts or orders.
- Connection pooling, async database drivers.

## 7. Dependencies & Assumptions

- `dhaba/config.py`, `dhaba/logs.py`, `dhaba/errors.py`, `dhaba/models.py` are ready and read-only.
- Python 3.11+ (`sqlite3` stdlib), uv environment synced (`uv sync`).
- `tests/conftest.py` already creates a fresh DB per test.

## 8. Definition of Done

- [ ] `connect()` implemented only where the TODO markers are.
- [ ] `uv run pytest tests/test_1_database.py` → 4 passed.
- [ ] `uv run main.py` no longer fails at table creation (at least until the command loop).
- [ ] No secrets/plaintext credentials handled.
- [ ] Author can explain `try / except / finally`, commit vs rollback.
