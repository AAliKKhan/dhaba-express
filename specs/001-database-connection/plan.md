# 001 — Implementation Plan: Database Connection

**Spec:** `specs/001-database-connection/spec.md`
**Branch:** `001-database-connection`

## 1. Approach

Implement `connect()` as a `contextlib.contextmanager` generator in `dhaba/database.py`. Open SQLite, configure row factory, hand the connection to the caller via `yield`, then commit/rollback in the appropriate branch and close unconditionally.

## 2. Files to Change

| File | Symbols | Change |
|---|---|---|
| `dhaba/database.py` | `connect` | Replace `raise NotImplementedError` with the context manager implementation |
| `dhaba/database.py` | `TABLES`, `MENU`, `create_tables` | Read-only, no change |

## 3. Design Decisions & Rationale

- **Read `config.DB_PATH` inside `connect()`** — tests `monkeypatch.setattr(config, "DB_PATH", ...)`; importing the value once would break isolation.
- **`with` statement on the raw connection?** — Not used; tests require the connection to be **closed** after the block (`with sqlite3.connect(...)` only commits/rolls back, it does not close). An explicit `try/except/finally` is required.
- **`except Exception` then `rollback` then `raise`** — `BaseException` (e.g. `KeyboardInterrupt`) also triggers `finally` close; rollback is irrelevant on process exit. Catching `Exception` keeps rollback semantics clear.
- **`sqlite3.Row`** — required by tests and every later module (`row["name"]`, `row["price"]`).
- **Type hints** — `Iterator[sqlite3.Connection]` from `collections.abc` (already imported).

## 4. Error & Logging Behaviour

| Situation | Error raised | Handled where | Log level |
|---|---|---|---|
| Body raises `ValueError` | original `ValueError` re-raised after rollback | caller (`app.handle` later) | none here |
| DB unreachable/locked | `sqlite3.Error` propagates | caller | none here |

## 5. Security Considerations

- Parameterised SQL is used by `create_tables()` (already provided).
- `config.DB_PATH` comes from `.env` (git-ignored); no hardcoded secrets.

## 6. Verification

```bash
uv run sync
uv run pytest tests/test_1_database.py -x
uv run pytest tests/test_1_database.py
```

Expected: 4 passed.

## 7. Risks & Mitigations

- **Forgetting `row_factory`** → `row["name"]` fails with `TypeError`; set it before `yield`.
- **Forgetting `raise` after rollback** → `test_an_error_undoes_the_changes` fails because the exception is swallowed.
- **Closing inside `try`** → connection leaks when an error occurs; always use `finally`.
- **Calling `commit()` in `finally`** → would save the failed changes; commit only on the success path.

## 8. Rollback / Follow-ups

Revert the commit on this branch. Later milestones depend on this contract; do not rename `connect`.
