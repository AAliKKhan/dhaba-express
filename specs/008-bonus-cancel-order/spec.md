# 008 — Bonus: Cancel an Unpaid Order

**Type:** Bonus idea (deck slide 59, first bullet)
**Status:** Approved
**Test gate:** `uv run pytest tests/test_8_bonus.py` + full `uv run pytest` (35 core + 8 bonus = 43)
**Constitution refs:** §2 Security (authorization), §3 Errors, §5 Modular, §7 Honest Scope (bonus branch with own tests)

## 1. Purpose

Let a customer cancel one of their own orders while it is still **unpaid** (`status == "placed"`). Once payment has started or finished, the order cannot be cancelled. This closes the first bonus item on slide 59: *"Let a customer cancel an order that is not paid yet"*.

## 2. Glossary

| Term | Meaning |
|---|---|
| Cancelled | New terminal status `cancelled`; never cooked, never counted as revenue |
| Unpaid | Order still in `placed` status (payment not taken/cooked) |
| Own order | `order.user_id == user.id` |

## 3. User Scenarios & Acceptance Criteria

### 8.1 Cancel my unpaid order
- **Given** `sara` placed an order (`placed`)
- **When** `orders.cancel_order(sara, order.id)`
- **Then** returned order has `status == "cancelled"`, DB persisted (`orders_of(sara)[0].status == "cancelled"`)
- **Verified by:** `test_cancel_unpaid_order`

### 8.2 A cancelled order is not cooked or charged
- **Given** `sara` has one `placed` order and one cancelled order; payment + weather stubbed
- **When** `kitchen.process_all()` runs
- **Then** only the `placed` order is processed (`delivered`); the cancelled one stays `cancelled`
- **Verified by:** `test_cancelled_order_is_not_cooked`

### 8.3 Paid (or later) orders cannot be cancelled
- **Given** an order already moved to `paid`
- **When** cancel is attempted
- **Then** `BadOrder` is raised and status stays `paid`
- **Verified by:** `test_paid_order_cannot_be_cancelled`

### 8.4 Only the owner can cancel
- **Given** `sara`'s order
- **When** `ali` tries to cancel it
- **Then** `BadOrder` is raised with the same "does not exist" message as an unknown id (no information leak); `sara`'s order stays `placed`
- **Verified by:** `test_other_user_order_cannot_be_cancelled`

### 8.5 Unknown order id is refused
- **Given** order id 999 or 0 never existed
- **When** cancel is attempted
- **Then** `BadOrder` raised
- **Verified by:** `test_unknown_or_bad_id_is_refused`

### 8.6 Screen command `cancel <order_id>` works and lists status
- **Given** logged-in `sara` with order 1
- **When** `handle(session, "cancel 1")` then `"my-orders"`
- **Then** reply is `Order 1 cancelled` and `my-orders` shows `[cancelled]`
- **Verified by:** `test_cancel_command_from_screen`

### 8.7 Login and input validation on the command
- **Given** a session with no user; then a logged-in user
- **When** `cancel 1` without login; `cancel` (missing id), `cancel abc`, `cancel 42` (unknown)
- **Then** no exception escapes `handle`: login message contains `log in`; others return friendly strings
- **Verified by:** `test_cancel_needs_login_and_valid_id`

### 8.8 Cancelled orders change the report only in counts, not money
- **Given** one delivered `chai` x2 (Rs 160) and one cancelled `karahi`
- **When** `build_report(orders.all_orders())`
- **Then** `orders == 2`, `revenue == 160`, `best_seller == "chai"`, `by_status == {"delivered": 1, "cancelled": 1}`
- **Verified by:** `test_report_excludes_cancelled_orders`

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | Add `orders.cancel_order(user: User, order_id: int) -> Order`. | MUST |
| FR-002 | Order must exist and belong to `user`; otherwise raise `BadOrder(f"Order {order_id} does not exist")` (same message for both cases). | MUST |
| FR-003 | Only `status == "placed"` may be cancelled; otherwise raise `BadOrder("Only unpaid orders can be cancelled")`. | MUST |
| FR-004 | On success call `set_status(order, "cancelled")` (persists DB row, mutates object, logs INFO) and return the order. | MUST |
| FR-005 | Add `@command("cancel")` async command in `app.py`: `session.require_user()`; `order_id` must be digits else `BadOrder("Order id must be a number")`; call `cancel_order`; return `f"Order {order.id} cancelled"`. | MUST |
| FR-006 | `process_all()` must not select cancelled orders (it queries `placed` only — no change needed; tested). | MUST |
| FR-007 | `build_report` must exclude cancelled orders from revenue/best seller (it filters `delivered` only — no change needed; tested). | MUST |
| FR-008 | Do not change the 35 core tests or existing public signatures. | MUST |

## 5. Non-Functional Requirements

- **Security:** authorization checked before status check; same error for not-own vs unknown id; no secrets logged; `require_user` first in command.
- **Errors:** all rule failures are `DhabaError` subclasses (`BadOrder`); `handle()` already turns them into `Sorry: ...`.
- **Logging:** reuse `set_status` INFO log `"Order <id> -> cancelled"`; no extra sensitive data.
- **Async:** command is `async def` for dispatcher consistency; no blocking work added.
- **Readability:** small focused function; no schema change; existing status column accepts `cancelled`.

## 6. Out of Scope

- Refunds or cancelling `failed` orders (keep to unpaid only).
- Cancelling orders during cooking/after payment (paid/cooked/delivered are terminal for cancellation).
- Other bonus ideas (staff role, lockout, multi-dish, resume) — separate specs.
- UI changes beyond the new `cancel` command.

## 7. Dependencies & Assumptions

- Milestones 1–7 implemented and merged (`orders`, `kitchen`, `report`, `app` behave as specified).
- SQLite `status` is free text with default `placed`; no migration required.
- `handle()` already handles `TypeError` for missing arguments and `DhabaError` for friendly replies.

## 8. Definition of Done

- [ ] New file `tests/test_8_bonus.py` with 8 tests, all passing.
- [ ] Full `uv run pytest` → 43 passed (35 core + 8 bonus).
- [ ] Manual: `order chai` then `cancel 1` shows cancelled in `my-orders`; `cook` skips it; `report` excludes its money.
- [ ] README / docs mention the bonus command and updated test count.
- [ ] Author can explain ownership check, state guard, and why existing `cook`/`report` need no change.
