# Dhaba Express — Project Overview Specification

**Spec ID:** 000-overview
**Status:** Approved (baseline)
**Source:** *Python for FastAPI* deck slides 46–60 + starter kit.

## 1. Purpose

Build the complete CLI order system of a small restaurant called **Dhaba Express**:

- Customers register and log in (passwords stored only as Argon2 hashes).
- Customers browse the menu, place orders, and view their own orders.
- The kitchen pays, cooks and delivers all waiting orders concurrently, with a limited number of stoves (2 by default), bounded payment timeout, retries, and live weather-based delivery time.
- The owner gets a sales report (counts, revenue from delivered orders only, best seller) that is also saved as `report.json`.
- 8 files to complete across 7 milestones, guarded by 35 ready tests.

## 2. Personas

| Persona | Goal |
|---|---|
| Customer | Register/login, order dishes, see only own orders, know delivery time |
| Kitchen staff (`cook`) | Process all waiting orders together |
| Owner (`report`) | See sales summary and best seller |
| Student developer | Implement TODOs milestone by milestone; pass tests; explain code |

## 3. Glossary

| Term | Meaning |
|---|---|
| `placed` → `paid` → `cooked` → `delivered` | Normal order lifecycle; any payment failure → `failed` |
| Stove | Concurrency slot limiting how many dishes cook at once (`config.STOVES`) |
| Delivery minutes | 50 when precipitation > 0, else 30; fallback 30 on weather error |
| `DhabaError` | Base class for all intentional business errors shown to users |
| `Session` | In-memory login state in `app.py` |

## 4. Functional Requirements (Project Level)

| ID | Requirement | Milestone |
|---|---|---|
| FR-00 | App starts via `uv run main.py`, sets up logging and tables, loops reading commands until `quit`. | 7 |
| FR-01 | `connect()` is a context manager: yields a `sqlite3.Connection` with `Row` factory; commits on success; rolls back and re-raises on error; always closes. | 1 |
| FR-02 | Schema creates `users`, `menu`, `orders` tables and seeds menu `chai(80,0.5)`, `naan(40,0.5)`, `karahi(1200,2)`, `biryani(350,1.5)`. | ready |
| FR-03 | `@command(name)` registers a function in `COMMANDS[name]` and returns it unchanged. | 2 |
| FR-04 | `@async_timer` wraps async funcs with `@wraps`, logs `<name> took <seconds>s` at INFO even on failure, returns result/re-raises. | 2 |
| FR-05 | `@retry(times, on)` retries async funcs only for `on` errors up to `times` total attempts, logs a WARNING per failure, re-raises after last attempt; other errors propagate immediately. | 2 |
| FR-06 | `register(username, password)`: rejects passwords < 8 chars with `DhabaError`; stores Argon2id hash; duplicate username → `UsernameTaken`; returns `User`. | 3 |
| FR-07 | `login(username, password)`: finds user with `?`; unknown user or wrong password → identical `LoginFailed`; returns `User`. | 3 |
| FR-08 | `get_menu()` returns `{name: Dish}` from database. | 4 |
| FR-09 | `place_order(user, dish_name, quantity=1)`: unknown dish → `BadOrder`; quantity not in 1..20 → `BadOrder`; total = db price × quantity; inserts row; logs; returns `Order` with status `placed`. | 4 |
| FR-10 | `orders_of(user)` returns only that user's orders. | 4 |
| FR-11 | `orders_with_status(status)` returns all orders with status; `all_orders()` yields orders lazily; `set_status(order, status)` updates object and DB and logs. | 4 |
| FR-12 | `take_payment(order)`: bounded by `asyncio.timeout(config.PAYMENT_TIMEOUT)`; converts `TimeoutError`/`ConnectionError` to `PaymentFailed(order.id)`; retried 3 times via `@retry`. | 5 |
| FR-13 | `delivery_minutes(client)`: GET weather for Karachi precip; > 0 → 50 else 30; any error/malformed/HTTP failure → log WARNING and return 30. | 5 |
| FR-14 | `process_order(order, dish, stoves)`: `take_payment`; on `PaymentFailed` log, set `failed`, return; else set `paid`, acquire stove, cook `dish.cook_seconds`, set `cooked`, wait 0.2s, set `delivered`. | 6 |
| FR-15 | `process_all()`: gets `placed` orders and menu, one `Semaphore(config.STOVES)`, one `httpx2.AsyncClient`, runs `delivery_minutes` and all `process_order` in one `TaskGroup`, returns `(orders, minutes)`. | 6 |
| FR-16 | `build_report(orders)`: `orders` total count, `by_status` counts, `revenue` sum of totals of delivered orders only, `best_seller` most sold dish among delivered (None if none). | 7 |
| FR-17 | `save_report(report, path="report.json")` writes JSON using `with`. | 7 |
| FR-18 | Commands: `register`, `login`, `menu` are ready; implement `order <dish> [qty]` (requires login, numeric qty, friendly result with id/dish/Rs total), `my-orders` (requires login, `quantity x dish` lines), `cook` (requires login, runs `process_all`, prints per-order result and delivery time), `report` (requires login, builds, saves and shows report). | 7 |
| FR-19 | `handle()` never crashes: unknown command lists commands + quit; `DhabaError` → `Sorry: <msg>`; bad args → friendly message logged; unexpected → `Something went wrong. The details are in the log file.` | ready/7 |

## 5. Non-Functional Requirements

- **Security:** see constitution §2 (Argon2id, `?` placeholders, `.env` ignored, no secret logging, same login failure message).
- **Errors/logging:** domain errors are `DhabaError` subclasses; unexpected errors logged with traceback; log to `configured LOG_FILE` via rotating handler; stdout only for user output.
- **Async:** no blocking calls inside `async def`; timeouts on payment and HTTP; bounded concurrency; `TaskGroup` coordination.
- **Tooling:** Python ≥ 3.11, uv, deps `argon2-cffi`, `httpx2`, `python-dotenv`; dev `pytest`.
- **Quality:** type hints, dataclasses, modular files, readable for beginners.

## 6. Order Lifecycle

```text
placed ──payment ok──▶ paid ──stove free & cooked──▶ cooked ──rider 0.2s──▶ delivered
   │
   └──payment fails 3×──▶ failed   (only this order stops; others continue)

Weather API down / malformed ⇒ log WARNING, delivery time = 30 min (business continues)
```

## 7. Architecture / File Map

```text
main.py                 asyncio.run(run())
dhaba/
  config.py             .env settings: DB_PATH, LOG_FILE, WEATHER_URL, STOVES=2, PAYMENT_TIMEOUT=2
  logs.py               setup_logging(): rotating file handler, INFO
  errors.py             DhabaError, UsernameTaken, LoginFailed, LoginRequired, BadOrder, PaymentFailed
  models.py             @dataclass User, Dish, Order
  database.py           connect() [TODO], create_tables(), TABLES, MENU
  decorators.py         COMMANDS, command(), async_timer(), retry() [TODO]
  accounts.py           register(), login() [TODO]
  orders.py             get_menu(), place_order(), orders_of(), orders_with_status(), set_status(), all_orders() [TODO]
  services.py           call_payment_company() (pretend), take_payment(), delivery_minutes() [TODO]
  kitchen.py            process_order(), process_all() [TODO]
  report.py             build_report(), save_report() [TODO]
  app.py                Session, register/login/menu (ready), order/my-orders/cook/report [TODO], handle() (ready), run()
tests/
  conftest.py           fresh DB per test (tmp_path + monkeypatch config.DB_PATH)
  test_1_database.py    (4 tests)   test_5_services.py   (7 cases)
  test_2_decorators.py  (5 tests)   test_6_kitchen.py    (3 tests)
  test_3_accounts.py    (6 tests)   test_7_app.py        (4 tests)
  test_4_orders.py      (6 cases)
```

## 8. Milestones

| # | Milestone | Spec folder / branch | Test gate | Rubric focus |
|---|---|---|---|---|
| 1 | Set up & database connection | `specs/001-database-connection/` · `001-database-connection` | `tests/test_1_database.py` | Errors, resource safety |
| 2 | Three decorators | `specs/002-decorators/` · `002-decorators` | `tests/test_2_decorators.py` | Decorators, logging |
| 3 | Accounts & passwords | `specs/003-accounts/` · `003-accounts` | `tests/test_3_accounts.py` | Security (Argon2, injection) |
| 4 | Menu & orders | `specs/004-orders/` · `004-orders` | `tests/test_4_orders.py` | Validation, authorization, yield |
| 5 | Payment & weather | `specs/005-services/` · `005-services` | `tests/test_5_services.py` | Timeouts, retries, graceful degradation |
| 6 | Kitchen | `specs/006-kitchen/` · `006-kitchen` | `tests/test_6_kitchen.py` | TaskGroup, Semaphore, async timing |
| 7 | Report & commands | `specs/007-report-and-app/` · `007-report-and-app` | `tests/test_7_app.py` then full `uv run pytest` | End-to-end, JSON, robustness |

## 9. Out of Scope (Milestones 1–7)

Bonus ideas from slide 59 (cancel unpaid order, staff role, account lockout after 5 wrong passwords, multi-dish orders, resuming interrupted orders) — separate bonus branch/PR with own tests. FastAPI migration is also out of scope; it is the next course.

## 10. Grading & Hand-in

| Part | Criteria | Marks |
|---|---|---|
| It works | All 35 tests pass; program runs start to finish | 35 |
| Async | Orders concurrently, 2 stoves, timeouts, retries | 20 |
| Errors and logs | No crash on wrong input; useful log file | 15 |
| Security | Hashed passwords, `?` in SQL, no secrets in code/logs | 15 |
| Explain it | Explain any function the teacher picks | 15 |
| Bonus | Bonus idea + own test | +10 |

Hand in: public GitHub repo link, README with run instructions, short video or screenshots of one full order, `.env` absent from repo.
