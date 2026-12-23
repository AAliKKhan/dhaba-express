# 003 — Implementation Plan: Accounts & Passwords

**Spec:** `specs/003-accounts/spec.md`
**Branch:** `003-accounts`

## 1. Approach

Implement `register` and `login` in `dhaba/accounts.py` on top of `connect()`. Keep category separation: account rules + hashing here, SQL only through the context manager, errors from `errors.py`.

## 2. Files to Change

| File | Symbols | Change |
|---|---|---|
| `dhaba/accounts.py` | `register` | Validate password length, hash, insert with `?`, map `IntegrityError` → `UsernameTaken`, return `User` |
| `dhaba/accounts.py` | `login` | Select with `?`, `LoginFailed` when missing, `hasher.verify`, map mismatch, return `User` |
| `dhaba/accounts.py` | imports | Read-only (`PasswordHasher`, `VerifyMismatchError`, `sqlite3`, models, errors) |

## 3. Design Decisions & Rationale

- **`register` transaction:** everything in one `with connect() as db:`. The `INSERT` uses `(username, hasher.hash(password))`; `cursor.lastrowid` becomes `User.id`.
- **IntegrityError handling:** catch around the `db.execute(...)` (inside the with) and `raise UsernameTaken(username) from error`. Note: rollback runs in `connect()`'s except when the error propagates; raising a new error inside the same block still triggers rollback because the new exception leaves the block. Either catching outside the `with` or inside is valid; prefer catching `sqlite3.IntegrityError` around execute and raising `UsernameTaken`.
- **Short password check before hashing** — avoid expensive hashing and DB work for refused input.
- **Login unknown vs wrong:** fetch row; if `row is None: raise LoginFailed()`. Then `try: hasher.verify(...) except VerifyMismatchError as error: raise LoginFailed() from error`. This guarantees the exact same message (from `LoginFailed` class, already defined).
- **`raise ... from error`** preserves the original verification error for logs (course slide requirement).
- **Hash verification timing:** Argon2 verification is slow; acceptable because callers offload to threads.
- **Don't log password/hash** in any debug message.

## 4. Error & Logging Behaviour

| Situation | Error raised | Handled where | Log level |
|---|---|---|---|
| Password < 8 chars | `DhabaError("Password must be at least 8 characters")` | `app.handle` → friendly `Sorry:` | optional INFO/WARNING, no password |
| Duplicate username | `UsernameTaken(username)` | `app.handle` | optional INFO |
| Unknown username | `LoginFailed` | `app.handle` | none (avoid user enumeration) |
| Wrong password | `LoginFailed` chained from `VerifyMismatchError` | `app.handle` | optional WARNING without password |

## 5. Security Considerations

- `?` placeholders in both SELECT and INSERT (blocks SQL injection as tested).
- Argon2id hash is salted automatically by `PasswordHasher`.
- Never store or return plain password; never log it.
- Same error message for unknown user and wrong password.

## 6. Verification

```bash
uv run pytest tests/test_3_accounts.py -x
uv run pytest tests/test_3_accounts.py
```

Expected: 6 passed.

## 7. Risks & Mitigations

- **Forgetting `raise ... from error`** → not test-fatal but loses log cause; include it per slide 52.
- **Using f-string SQL** → injection test fails.
- **Returning user with wrong id** → `test_register_then_login` equality fails; use `cursor.lastrowid`.
- **Catching `IntegrityError` via broad `Exception`** → hides real errors; catch exactly `sqlite3.IntegrityError`.
- **Dataclass equality** — `User` is `@dataclass`, equality compares `id` and `username`; construct both consistently.

## 8. Rollback / Follow-ups

Revert branch commit. Milestone 4 tests depend on `accounts.register`; `app.py` register/login commands are already wired to these functions.
