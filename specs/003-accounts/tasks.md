# 003 — Tasks: Accounts & Passwords

**Spec:** `specs/003-accounts/spec.md` · **Plan:** `specs/003-accounts/plan.md`

- [x] T001 Read `dhaba/accounts.py`, `dhaba/errors.py`, `dhaba/models.py`, `tests/test_3_accounts.py`
- [x] T002 `register`: validate `len(password) >= 8`, else raise `DhabaError`
- [x] T003 `register`: hash with `hasher.hash(password)` and insert username + hash using `?` placeholders inside `with connect()`
- [x] T004 `register`: catch `sqlite3.IntegrityError` and raise `UsernameTaken(username)`
- [x] T005 `register`: return `User(id=lastrowid, username=username)`
- [x] T006 `login`: SELECT user by `?`; if missing raise `LoginFailed()`
- [x] T007 `login`: `hasher.verify(row["password_hash"], password)`; on `VerifyMismatchError` raise `LoginFailed() from error`
- [x] T008 `login`: return `User(id=row["id"], username=row["username"])`
- [x] T009 Run `uv run pytest tests/test_3_accounts.py -x` → 6 passed
- [x] T010 Inspect DB or test output to confirm stored hash starts with `$argon2id$` and no plaintext
- [x] T011 Run `uv run pytest` for regressions
- [x] T012 Self-review security checklist (placeholders, same error message, no secrets logged)
- [ ] T013 Commit on branch `003-accounts` and open PR to `main` with spec linked (committed & pushed; PR not opened)
