# 006 — Kitchen (Concurrent Order Processing)

**Milestone:** 6 of 7
**Status:** Approved
**Test gate:** `uv run pytest tests/test_6_kitchen.py`
**Constitution refs:** §1 Tests, §2 Security (authorization not here), §3 Errors, §4 Async (TaskGroup, Semaphore, timer)

## 1. Purpose

Implement `dhaba/kitchen.py` — the heart of the project: move every waiting (`placed`) order through `paid → cooked → delivered` concurrently, with at most `config.STOVES` dishes cooking at the same moment, isolation of payment failures per order, and delivery time fetched concurrently from the weather service.

## 2. Glossary

| Term | Meaning |
|---|---|
| Stove | Concurrency slot; `asyncio.Semaphore(config.STOVES)` |
| `process_order` | One order's lifecycle coroutine |
| `process_all` | Orchestrator decorated with `@async_timer` |
| `TaskGroup` | `asyncio` structured concurrency; cancels siblings if an unhandled error escapes |
| `payment` | `services.take_payment(order)` (may raise `PaymentFailed` after retries) |
| `delivery_minutes` | Weather-based minutes; monkeypatched in kitchen tests (no internet) |

## 3. User Scenarios & Acceptance Criteria

### 6.1 All waiting orders are delivered
- **Given** 3 `placed` chai orders and payment always succeeds; weather returns 30
- **When** `process_all()` is awaited
- **Then** returned `done` orders all have status `"delivered"` and `minutes == 30`
- **Verified by:** `test_all_orders_are_delivered`

### 6.2 Only two stoves work at once
- **Given** `STOVES = 2`, 4 `placed` chai orders (each `cook_seconds = 0.5`), payment instant, weather 30
- **When** `process_all()` is timed
- **Then** wall time is between 1.1s and 1.9s (two rounds of 0.5s cooking, not 0.5s or 2.0s)
- **Verified by:** `test_only_two_stoves_work_at_once`

### 6.3 One failed payment does not stop the others
- **Given** first order always fails payment (`ConnectionError`), second succeeds
- **When** `process_all()` is awaited
- **Then** `orders.orders_of(sara)` statuses are `["failed", "delivered"]` in order
- **Verified by:** `test_one_failed_payment_does_not_stop_the_others`

### 6.4 Payment failure is contained
- **Given** a failing payment
- **When** `process_order` handles it
- **Then** it logs, sets `failed`, and returns normally — never lets the error escape into the `TaskGroup`
- **Verified by:** test 6.3 (if the error escapes, `TaskGroup` cancels all siblings and order 2 stays non-delivered)

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | `process_order(order, dish, stoves)`: `await take_payment(order)`; on `PaymentFailed`: log (WARNING/ERROR), `set_status(order, "failed")`, return. | MUST |
| FR-002 | On successful payment: `set_status(order, "paid")`. | MUST |
| FR-003 | Acquire a stove with `async with stoves:`; while holding it `await asyncio.sleep(dish.cook_seconds)`; after (or inside before release) `set_status(order, "cooked")`. | MUST |
| FR-004 | After cooking: `await asyncio.sleep(0.2)` for the rider, then `set_status(order, "delivered")`. | MUST |
| FR-005 | `process_all()` keeps `@async_timer`; reads `waiting = orders_with_status("placed")` and `menu = get_menu()`. | MUST |
| FR-006 | `process_all()` creates one `stoves = asyncio.Semaphore(config.STOVES)` and one `httpx2.AsyncClient(timeout=5)` context (`async with`). | MUST |
| FR-007 | Inside one `async with asyncio.TaskGroup() as tg:` start `minutes = tg.create_task(delivery_minutes(client))` and `tg.create_task(process_order(order, menu[order.dish], stoves))` for each waiting order. | MUST |
| FR-008 | Return `(waiting, minutes.result())`. | MUST |
| FR-009 | `delivery_minutes` must be looked up as the imported name in `kitchen` (`from dhaba.services import delivery_minutes`) so tests can monkeypatch `kitchen.delivery_minutes`. | MUST |
| FR-010 | Use `set_status` from `orders` for every transition; log transitions concisely (no secrets). | MUST |
| FR-011 | `process_order` must not raise `PaymentFailed` or other expected domain errors to the `TaskGroup`. | MUST |

## 5. Non-Functional Requirements

- **Concurrency:** all waiting orders processed in parallel via `TaskGroup`; cooking concurrency capped by `Semaphore(config.STOVES)`; weather lookup concurrent with orders.
- **Timing:** `test_only_two_stoves_work_at_once` window `1.1 < took < 1.9` requires semaphore to hold during the 0.5s cooking sleep; rider 0.2s may be inside or outside the stove slot (0.5+0.2=0.7 per round → 1.4s; outside → 1.2s; both inside window).
- **Async hygiene:** no blocking calls; all sleeps via `asyncio.sleep`.
- **Logging:** `@async_timer` logs duration at INFO; failure logged; status logs handled by `orders.set_status`.
- **Isolation/error handling:** payment failure affects only its own order; weather failure already degrades to 30 in `delivery_minutes`.

## 6. Out of Scope

- Payment/weather internals (milestone 5).
- `all_orders`, reports, CLI commands (milestone 7).
- Persistent recovery of in-progress orders (bonus).
- Staff authorization for `cook` (bonus; milestone 7 only requires login).

## 7. Dependencies & Assumptions

- Milestones 1–5 implemented; `orders.set_status` mutates the `Order` objects in the `waiting` list, so returned orders reflect final status.
- `services.call_payment_company` is monkeypatched by tests.
- `kitchen.delivery_minutes` is monkeypatched by `no_internet` fixture to return 30.
- `Dish.cook_seconds`: chai 0.5, naan 0.5, karahi 2, biryani 1.5; `config.STOVES` default 2.
- pytest fixture `fresh_database` provides isolated DB per test.

## 8. Definition of Done

- [ ] `uv run pytest tests/test_6_kitchen.py` → 3 passed.
- [ ] Timing test passes reliably (run at least twice).
- [ ] Failed payment does not cancel sibling orders.
- [ ] Full `uv run pytest` shows only milestone-7 failures remaining.
- [ ] Author can explain `TaskGroup`, `Semaphore`, and why `process_order` catches `PaymentFailed`.
