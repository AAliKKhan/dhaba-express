# 003 — Accounts & Passwords

**Milestone:** 3 of 7
**Status:** Approved
**Test gate:** `uv run pytest tests/test_3_accounts.py`
**Constitution refs:** §1 Tests, §2 Security (NON-NEGOTIABLE), §3 Errors

## 1. Purpose

Implement customer registration and login in `dhaba/accounts.py`. Passwords are never stored in plain text — only Argon2id hashes — and login must not leak whether a username exists.

## 2. Glossary

| Term | Meaning |
|---|---|
| Argon2id | Slow, salted password hash (`argon2-cffi`, OWASP recommended) |
| Salt | Random data mixed into each hash so equal passwords hash differently |
| `VerifyMismatchError` | Raised by `PasswordHasher.verify` when password does not match |
| `UsernameTaken` | Domain error: username already registered |
| `LoginFailed` | Domain error with one fixed message for all login failures |

## 3. User Scenarios & Acceptance Criteria

### 3.1 Register then login returns the same user
- **Given** no users exist
- **When** `register("sara", "chai-lover-99")` then `login("sara", "chai-lover-99")`
- **Then** the returned `User` equals the registered `User` (`id` and `username`)
- **Verified by:** `test_register_then_login`

### 3.2 Plaintext password is never stored
- **Given** registered user `sara`
- **When** reading `password_hash` from `users`
- **Then** it does not contain `"chai-lover-99"` and starts with `"$argon2id$"`
- **Verified by:** `test_password_is_not_stored`

### 3.3 Wrong password and unknown user look identical
- **Given** registered user `sara`
- **When** logging in as `sara` with wrong password and as `nobody` with any password
- **Then** both raise `LoginFailed` with the exact same message string
- **Verified by:** `test_wrong_password_and_unknown_user_look_the_same`

### 3.4 Username can be used only once
- **Given** `sara` is registered
- **When** `register("sara", "another-pass")`
- **Then** raises `UsernameTaken`
- **Verified by:** `test_name_can_be_used_once`

### 3.5 Short password is refused
- **Given** a password shorter than 8 characters (`"123"`)
- **When** `register("sara", "123")`
- **Then** raises a `DhabaError`
- **Verified by:** `test_short_password_is_refused`

### 3.6 SQL injection in username fails
- **Given** registered user `sara`
- **When** `login("x' OR '1'='1", "chai-lover-99")`
- **Then** raises `LoginFailed` (no row matched)
- **Verified by:** `test_sql_injection_does_not_work`

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | `register(username, password)`: if `len(password) < 8`, raise `DhabaError` with a clear message. | MUST |
| FR-002 | `register`: hash password with module-level `hasher = PasswordHasher()` (`hasher.hash(password)`). | MUST |
| FR-003 | `register`: insert username and hash using `?` placeholders (no f-strings/concatenation). | MUST |
| FR-004 | `register`: convert `sqlite3.IntegrityError` (unique username) into `UsernameTaken(username)`. | MUST |
| FR-005 | `register`: return `User(id=new_id, username=username)`. | MUST |
| FR-006 | `login(username, password)`: select user by username using `?` placeholder. | MUST |
| FR-007 | `login`: if no row, raise `LoginFailed()` (message `"Wrong username or password"`). | MUST |
| FR-008 | `login`: verify with `hasher.verify(row["password_hash"], password)`; on `VerifyMismatchError` raise `LoginFailed() from error`. | MUST |
| FR-009 | `login`: return `User(id=row["id"], username=row["username"])`; identical failure message for all failure modes. | MUST |
| FR-010 | Both functions use `with connect() as db:` from `dhaba.database`. | MUST |

## 5. Non-Functional Requirements

- **Security:** Argon2id only; 8-char minimum; identical login error messages; parameterised SQL; no password/hash in log messages.
- **Concurrency (downstream):** `app.py` calls these functions through `asyncio.to_thread` because hashing is intentionally slow; functions themselves stay synchronous.
- **Errors:** only `DhabaError` subclasses for expected rule violations.
- **Logging:** optional INFO logs that must contain only username/user id, never password or hash.

## 6. Out of Scope

- Login sessions/state (handled by `app.Session`).
- Password reset, email verification, account lockout (bonus).
- Username/password format rules beyond the 8-character minimum.

## 7. Dependencies & Assumptions

- Milestone 1 `connect()` must be implemented.
- `dhaba/errors.py` provides `DhabaError`, `LoginFailed`, `UsernameTaken`.
- `dhaba/models.py` provides `User(id: int, username: str)` dataclass.
- `argon2-cffi` is already a dependency with module-level `hasher` and imports in place.

## 8. Definition of Done

- [ ] `uv run pytest tests/test_3_accounts.py` → 6 passed.
- [ ] Database stores `$argon2id$...` hashes only.
- [ ] SQL injection test passes (placeholder used).
- [ ] No secrets logged; no new dependency added.
- [ ] Author can explain hash vs encryption, salt, and timing-safe verification.
