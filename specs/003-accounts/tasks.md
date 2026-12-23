# 003 — Tasks: Accounts & Passwords

**Spec:** `specs/003-accounts/spec.md` · **Plan:** `specs/003-accounts/plan.md`

- [ ] T001 Read `dhaba/accounts.py`, `dhaba/errors.py`, `dhaba/models.py`, `tests/test_3_accounts.py`
- [ ] T002 `register`: validate `len(password) >= 8`, else raise `DhabaError`
- [ ] T003 `register`: hash with `hasher.hash(password)` and insert username + hash using `?` placeholders inside `with connect()`
- [ ] T004 `register`: catch `sqlite3.IntegrityError` and raise `UsernameTaken(username)`
- [ ] T005 `register`: return `User(id=lastrowid, username=username)`
- [ ] T006 `login`: SELECT user by `?`; if missing raise `LoginFailed()`
- [ ] T007 `login`: `hasher.verify(row["password_hash"], password)`; on `VerifyMismatchError` raise `LoginFailed() from error`
- [ ] T008 `login`: return `User(id=row["id"], username=row["username"])`
- [ ] T009 Run `uv run pytest tests/test_3_accounts.py -x` → 6 passed
- [ ] T010 Inspect DB or test output to confirm stored hash starts with `$argon2id$` and no plaintext
- [ ] T011 Run `uv run pytest` for regressions
- [ ] T012 Self-review security checklist (placeholders, same error message, no secrets logged)
- [ ] T013 Commit on branch `003-accounts` and open PR to `main` with spec linked
