# Explain It — Study Guide

Short answers for the **"Explain it" (15 marks)** viva, plus where each rubric area lives in the code.

## Run & verify

```bash
uv sync
copy .env.example .env
uv run pytest          # 43 passed (35 core + 8 bonus)
uv run main.py
```

## How one request flows

`main.py` → `app.run()` sets up logging + tables, opens a `Session`, reads lines off the event loop with `asyncio.to_thread(input, ...)`, and passes each line to `app.handle()`. `handle()` splits the line, looks the name up in `COMMANDS` (filled by `@command`), awaits the handler, and turns `DhabaError` / `TypeError` / anything else into friendly text. Commands call the domain modules (`accounts`, `orders`, `services`, `kitchen`, `report`), which use `database.connect()` for SQLite and `decorators` for registration/retry/timing.

## Functions you may be asked about

| Symbol | What to say |
|---|---|
| `database.connect()` (`database.py:37`) | `@contextmanager` that opens SQLite with `Row` factory, yields it, **commits on success**, **rolls back and re-raises on any exception**, and **always closes** in `finally`. Used as `with connect() as db`. |
| `decorators.command` (`decorators.py:11`) | Decorator factory: stores the function in `COMMANDS[name]` and returns it unchanged — same idea as `@app.get` registering a route. |
| `decorators.async_timer` (`decorators.py:21`) | Wraps an async function, records `time.perf_counter()`, awaits the function in `try`, logs elapsed time in `finally` (so even failures are timed), uses `@wraps` to keep metadata. |
| `decorators.retry` (`decorators.py:36`) | Async wrapper with a loop 1..`times`; catches only `on` exceptions, logs a warning per attempt, re-raises on the last attempt, returns the first success. |
| `accounts.register` (`accounts.py:16`) | Rejects passwords under 8 chars, hashes with Argon2 (`PasswordHasher.hash`), inserts with `?` placeholders; `sqlite3.IntegrityError` (UNIQUE) becomes `UsernameTaken`, chained with `raise ... from`. |
| `accounts.login` (`accounts.py:33`) | Looks up by username; missing user → `LoginFailed()`. Verifies Argon2 (`VerifyMismatchError` → `LoginFailed`) so both failure cases give the same generic message (no user enumeration). Returns a `User`. |
| `orders.place_order` (`orders.py:35`) | Validates dish from menu and `1 <= quantity <= 20` (`BadOrder`), computes total from **DB price** (not client input), inserts and returns `Order` with `cursor.lastrowid`. |
| `orders.set_status` (`orders.py:89`) | One parameterised `UPDATE`, then mutates the in-memory order and logs INFO `Order <id> -> <status>`. |
| `orders.orders_of` (`orders.py:70`) | `WHERE user_id = ?` — customers only ever see their own orders. |
| `orders.cancel_order` (`orders.py:53`) | Bonus: own order only (unknown and not-owned share the same "does not exist" error), only while `placed`; persists `cancelled` via `set_status`. |
| `orders.all_orders` (`orders.py:99`) | Generator that yields rows one at a time inside the connection — report never builds the full table in memory. |
| `services.take_payment` (`services.py:24`) | `@retry(times=3, on=PaymentFailed)`; `asyncio.timeout(config.PAYMENT_TIMEOUT)` bounds each attempt; `TimeoutError`/`ConnectionError` are converted to `PaymentFailed` with `from`. |
| `services.delivery_minutes` (`services.py:34`) | Calls Open-Meteo with `httpx2.AsyncClient`, `raise_for_status()`, reads `current.precipitation`; any error is caught, logged as WARNING, and defaulted to 30 — weather can never crash cooking. |
| `kitchen.process_order` (`kitchen.py:17`) | Payment first; on `PaymentFailed` sets `failed` and returns. Else `paid` → acquire semaphore (`async with stoves`) around `asyncio.sleep(cook_seconds)` → `cooked` → 0.2s rider → `delivered`. |
| `kitchen.process_all` (`kitchen.py:36`) | `@async_timer`. Reads `placed` orders, creates `Semaphore(config.STOVES)` (2 by default), opens one `httpx2.AsyncClient(timeout=5)`, and runs the weather task plus one `process_order` task per order in a single `asyncio.TaskGroup`; returns `(waiting, minutes.result())`. |
| `report.build_report` (`report.py:9`) | Materialises the iterable once, counts statuses with `Counter`, sums revenue and quantities **only for `delivered`**, picks `most_common(1)` or `None`. |
| `report.save_report` (`report.py:26`) | Writes JSON with `indent=2`, UTF-8, `ensure_ascii=False`. |
| `app.Session.require_user` (`app.py:24`) | Raises `LoginRequired` when nobody is logged in — 401-like guard for `order`, `my-orders`, `cancel`, `cook`, `report`. |
| `app.handle` (`app.py:103`) | Dispatch + error boundary: unknown command lists commands; `DhabaError` → `Sorry: <message>`; `TypeError` (missing args) → log traceback + `Please check what you typed after <name>`; any other `Exception` → log traceback + generic message. |
| `app.register` / `login` (`app.py:30`, `app.py:38`) | `getpass` hides the password, and both `getpass` and the slow Argon2 calls run in `asyncio.to_thread` so they don't block the event loop. |

## Rubric self-check

| Part | Marks | Where / why |
|---|---|---|
| It works | 35 | All 35 starter tests untouched and passing; full run: `register → order → my-orders → cancel → cook → report → quit` (see `docs/DEMO.md`). |
| Async | 20 | `TaskGroup` runs weather + every order together (`kitchen.py:44`); `Semaphore(config.STOVES)` caps concurrent stoves; `asyncio.timeout` + 3 retries on payments; `httpx2.AsyncClient`; blocking `getpass`/`input`/hashing off-loaded with `to_thread`; `@async_timer` logs duration. |
| Errors and logs | 15 | Domain errors are `DhabaError` subclasses; `handle()` turns them into messages and logs unexpected ones with traceback; invalid input never crashes (`test_7_app.py`); weather failure falls back to 30; `logs.py` writes to `LOG_FILE` (`dhaba.log`) while output stays on stdout. |
| Security | 15 | Argon2 hashes only (`accounts.py`); every SQL statement uses `?` placeholders; passwords read with `getpass` and never printed or logged; same message for wrong user/password; orders filtered by `user_id`; `.env`, `*.db`, `*.log` git-ignored; no secrets in code/logs. |
| Explain it | 15 | This guide + `specs/NNN-*/` design docs. |
| Bonus | +10 | Cancel an unpaid order: `specs/008-bonus-cancel-order/`, `tests/test_8_bonus.py`. |

## Likely questions

**Why `?` and never f-strings in SQL?** Placeholders keep values separate from SQL text, preventing SQL injection; f-strings would let input change the query.

**Why Argon2 and not SHA-256?** It is deliberately slow and memory-hard, so brute-forcing stolen hashes is expensive; Argon2 adds its own salt per password.

**Why `Semaphore` if `TaskGroup` already runs tasks concurrently?** `TaskGroup` starts every task at once; the semaphore is what limits how many actually cook at the same time (the two stoves), while the rest wait their turn.

**What happens if one order's task fails unexpectedly?** `TaskGroup` cancels the remaining tasks and re-raises the error group; `handle()` catches it, logs the traceback, and shows the generic "Something went wrong" message.

**Why is the weather call a task inside the `TaskGroup`?** It overlaps the network call with cooking instead of adding its latency before or after.

**Why does `delivery_minutes` catch every exception?** Delivery estimate is a nice-to-have; payment/cooking must still happen if the weather API is down, so it logs and returns 30.

**Why only `delivered` in revenue?** Placed/paid/cooked orders might fail or be cancelled; money is earned only once delivered (and failed/cancelled must not inflate sales).

**Why does `cancel_order` give the same error for someone else's order as for a missing one?** So a user cannot probe which order IDs exist for other users.

**Why run `getpass`/hashing with `asyncio.to_thread`?** Argon2 is intentionally CPU-heavy and `getpass`/`input` block; offloading keeps the event loop responsive.

**How does a command become available?** `@command("name")` registers the function in `COMMANDS` at import time; `handle()` looks it up and awaits it with the session and typed arguments.

**Where do errors get logged vs shown?** Users see short friendly text; tracebacks go to `dhaba.log` through the rotating/file handler set up in `logs.setup_logging()` (check `dhaba/logs.py`).
