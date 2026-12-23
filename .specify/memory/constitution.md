# Dhaba Express Constitution

**Version:** 1.0.0
**Ratified:** 2026-12-23
**Last amended:** 2026-12-23
**Source of truth:** *Python for FastAPI* deck (slides 46–60), student starter kit, and 35 ready tests.

This constitution defines the non-negotiable rules for every specification, plan, task, and line of code in the Dhaba Express project. If a spec, plan, or implementation conflicts with this document, the constitution wins.

---

## Core Principles

### 1. Tests Are the Executable Spec (NON-NEGOTIABLE)

- The 35 ready tests in `tests/` describe the required behaviour. We do **not** edit, weaken, or delete tests to make them pass.
- A milestone is **Done** only when `uv run pytest tests/test_<N>_<name>.py` passes completely.
- The full project is Done when `uv run pytest` passes all 35 tests and `uv run main.py` completes a full order journey.
- Tests for later milestones may fail until those milestones are implemented; that is expected and must not be worked around.
- Tests must remain deterministic: network calls are mocked or monkeypatched (`delivery_minutes`, `call_payment_company`), each test gets a fresh database via `tests/conftest.py`.

### 2. Security by Default (NON-NEGOTIABLE)

- **Passwords:** never stored, logged, or returned in plain text. Hash with Argon2id via `argon2-cffi` (`PasswordHasher`). Refuse passwords shorter than 8 characters.
- **Login errors:** unknown username and wrong password produce the **same** `LoginFailed` message ("Wrong username or password"). Never reveal whether a username exists.
- **SQL injection:** every SQL statement that touches user input uses `?` placeholders with values passed separately. Never build SQL with f-strings or string concatenation. All SQL lives in `database.py`, `accounts.py`, `orders.py`.
- **Secrets and settings:** all configuration comes from environment variables loaded in `dhaba/config.py` via `python-dotenv`. `.env` is git-ignored; only `.env.example` is committed. Never hardcode API keys, paths, limits, or passwords.
- **Logging hygiene:** never log passwords, password hashes, tokens, or keys.
- **User input is untrusted:** validate dish name, quantity (`1..20`), numeric quantity text, and arguments before touching the database. Prices and menu data always come from our database, never from the user.
- **Authorization:** `orders_of(user)` returns only that user's orders; commands that need identity (`order`, `my-orders`, `cook`, `report`) call `session.require_user()`.
- **No dangerous constructs:** no `eval`, no `pickle` on untrusted data, no bare `except:`.
- **Pretend payments:** the payment company is a simulation in `services.call_payment_company`; no real money or real credentials.

### 3. Fail Politely, Log Loudly

- Business-rule failures raise a subclass of `DhabaError` from `dhaba/errors.py` (`UsernameTaken`, `LoginFailed`, `LoginRequired`, `BadOrder`, `PaymentFailed`).
- Domain functions raise; the screen layer (`dhaba/app.py`) catches `DhabaError` and returns a friendly `Sorry: ...` sentence. The program must **never crash** on wrong input.
- Catch only the specific exception type you can handle; let unexpected errors surface to `handle()` where `logger.exception()` records the full traceback.
- Every meaningful state change and failure is logged with the standard `logging` module through `dhaba/logs.py` (rotating file handler, INFO level by default).
- External weather failure degrades gracefully: log a `WARNING` and return `30` minutes. A small extra must never stop the business.
- Resource cleanup is guaranteed: `database.connect()` commits on success, rolls back on error, and always closes; files are opened with `with`.

### 4. Async Discipline

- Use `async`/`await` only for waiting (I/O, sleeps, network, timers). Async is concurrency, not speed-up for calculations.
- Never call blocking functions (`time.sleep`, `requests`, synchronous heavy work) inside `async def`; offload them with `await asyncio.to_thread(...)` (as `app.py` already does for `getpass` and Argon2 hashing).
- Every external call has a bound: payment is wrapped in `asyncio.timeout(config.PAYMENT_TIMEOUT)`; the HTTP client uses a 5–10 second timeout.
- Transient failures are retried: `@retry(times=3, on=PaymentFailed)`; the original cause is preserved with `raise ... from error`.
- Concurrency is explicit and bounded: `asyncio.Semaphore(config.STOVES)` limits simultaneous cooking; `asyncio.TaskGroup()` runs all waiting orders plus the weather lookup together; `TaskGroup` cancels siblings only when an uncaught error escapes, so `process_order` must catch `PaymentFailed` itself.
- `@retry` and `@async_timer` preserve function metadata with `functools.wraps`.

### 5. Modular, Typed, Readable Code

- One module, one job, matching the starter layout:

  | Module | Responsibility |
  |---|---|
  | `config.py`, `logs.py`, `errors.py`, `models.py` | Settings, logging, error hierarchy, dataclasses (ready) |
  | `database.py` | Connection context manager and schema/menu seeding |
  | `decorators.py` | `@command`, `@async_timer`, `@retry` |
  | `accounts.py` | Register and login |
  | `orders.py` | Menu, placing orders, status transitions, queries |
  | `services.py` | Payment simulation and weather/delivery time |
  | `kitchen.py` | Concurrent order processing |
  | `report.py`, `app.py` | Sales report persistence and CLI commands |

- Public functions and methods carry type hints (`list[Order]`, `dict[str, Dish]`, `str | None`, return types).
- Data shapes use the dataclasses in `models.py` (`User`, `Dish`, `Order`). Do not invent parallel dictionaries.
- Prefer clear names and small functions over clever one-liners; the code should be explainable by a student in a viva.
- Generators (`all_orders()` yields) are used for potentially large result sets.
- Comments explain *why*, docstrings describe *what*; starter docstrings are preserved.

### 6. Minimal, Pinned Toolchain

- Python **3.11+**, managed exclusively with **uv** (`uv sync`, `uv run`, `uv add --dev`).
- Runtime dependencies are limited to `argon2-cffi`, `httpx2`, `python-dotenv`; dev dependency is `pytest`. Adding or removing a dependency requires updating `pyproject.toml` via `uv add`/`uv remove` and amending this constitution.
- No network access is required for tests; live weather uses Open-Meteo (free, non-commercial, no key) only in real runs.
- `.env` values: `DB_PATH`, `LOG_FILE`, `WEATHER_URL`, `STOVES` (default 2), `PAYMENT_TIMEOUT` (default 2s).

### 7. Honest Scope and Traceability

- Every feature maps to a numbered spec under `specs/NNN-<slug>/` (spec → plan → tasks), and every requirement traces to one or more tests or explicit rubric criteria.
- The bonus ideas (slides 58–59) are **out of scope** for milestones 1–7; they belong to a separate bonus branch/PR with their own tests. Implemented bonus: cancel an unpaid order (`008-bonus-cancel-order`, `tests/test_8_bonus.py`).
- The migration path to FastAPI (slide 59) is architectural guidance only; the project stays a CLI app (`main.py` → `dhaba/app.py`).

---

## Quality Gates

A change may merge to `main` only when all applicable gates pass:

1. **Milestone tests:** `uv run pytest tests/test_<N>_<name>.py` → all green.
2. **Full regression:** `uv run pytest` → 35 passed (from milestone 7 onward; 43 with the bonus tests).
3. **Manual smoke:** `uv run main.py` runs `register → order → my-orders → cook → report → quit` without a traceback.
4. **Security checklist:** no secrets in code/logs; `.env` untracked; `?` placeholders everywhere; passwords hashed; `eval`/`pickle` absent.
5. **Log/output separation:** program output stays on stdout; diagnostics go to `dhaba.log`.
6. **Spec compliance:** implementation matches the corresponding `specs/NNN-*/spec.md` acceptance criteria.

---

## Development Workflow (Spec-Driven Development)

1. **Spec first:** author/confirm `specs/NNN-<slug>/spec.md` (requirements, user scenarios, acceptance criteria tied to tests).
2. **Plan:** `specs/NNN-<slug>/plan.md` (files, design, risks, verification).
3. **Tasks:** `specs/NNN-<slug>/tasks.md` (ordered, checkable tasks with test commands).
4. **Branch:** one branch per milestone/feature named `NNN-<slug>` (e.g. `004-orders`). Branch from `main`, open a PR to `main`, link the spec folder.
5. **Implement** the TODO markers in the starter files only; do not restructure the provided framework or rename public symbols.
6. **Verify** with the milestone test command, then full `uv run pytest`.
7. **Review/Explain:** be able to explain any function in the milestone (rubric: "Explain it", 15 marks).

Branch map:

| Branch | Spec folder | Test file |
|---|---|---|
| `001-database-connection` | `specs/001-database-connection/` | `tests/test_1_database.py` |
| `002-decorators` | `specs/002-decorators/` | `tests/test_2_decorators.py` |
| `003-accounts` | `specs/003-accounts/` | `tests/test_3_accounts.py` |
| `004-orders` | `specs/004-orders/` | `tests/test_4_orders.py` |
| `005-services` | `specs/005-services/` | `tests/test_5_services.py` |
| `006-kitchen` | `specs/006-kitchen/` | `tests/test_6_kitchen.py` |
| `007-report-and-app` | `specs/007-report-and-app/` | `tests/test_7_app.py` |
| `008-bonus-cancel-order` | `specs/008-bonus-cancel-order/` | `tests/test_8_bonus.py` |
| `008-hand-in-materials` | `docs/DEMO.md`, `docs/screenshots/` | — (docs only) |

---

## Marking Alignment (for reference)

| Part | Full marks when… | Marks |
|---|---|---|
| It works | All 35 tests pass and full program runs | 35 |
| Async | Concurrent orders, two stoves, timeouts, retries | 20 |
| Errors and logs | No crash on bad input, useful log file | 15 |
| Security | Hashed passwords, `?` in SQL, no secrets in code/logs | 15 |
| Explain it | Can explain any function the teacher picks | 15 |
| Bonus | One bonus idea with own test | +10 |

Hand-in: GitHub link, README with run instructions, short video or screenshots of one full order, `.env` not in repository.

---

## Governance

- This constitution supersedes ad-hoc preferences and convenience shortcuts.
- Amendments require a version bump (`MAJOR.MINOR.PATCH`), a rationale in the change, and updates to affected specs/plans/tasks.
- Adding a test requires a spec requirement; changing a provided test requires a constitution amendment (discouraged).
- All PRs must verify compliance with the Quality Gates; complexity that violates simplicity must be justified in the plan.
