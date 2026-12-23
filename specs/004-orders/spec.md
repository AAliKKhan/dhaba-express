# 004 — Menu & Orders

**Milestone:** 4 of 7
**Status:** Approved
**Test gate:** `uv run pytest tests/test_4_orders.py`
**Constitution refs:** §1 Tests, §2 Security (untrusted input, authorization), §3 Errors, §5 Generators

## 1. Purpose

Implement menu reading, order placement, order queries, status updates and lazy iteration in `dhaba/orders.py`. All validation happens before writing; prices always come from the database; users only ever see their own orders.

## 2. Glossary

| Term | Meaning |
|---|---|
| Menu | DB table `menu(name, price, cook_seconds)`, seeded by `create_tables()` |
| `BadOrder` | Domain error for unknown dish / invalid quantity |
| Authorization | Filtering by `user_id` so users cannot read others' orders |
| Generator / `yield` | Produces orders one at a time without loading all in memory |
| Status | One of `placed`, `paid`, `cooked`, `delivered`, `failed` |

## 3. User Scenarios & Acceptance Criteria

### 4.1 Total is price × quantity, initial status `placed`
- **Given** registered user `sara`
- **When** `place_order(sara, "chai", 3)`
- **Then** returned `Order` has `total == 240`, `status == "placed"` (chai = Rs 80)
- **Verified by:** `test_total_is_price_times_quantity`

### 4.2 Unknown dish rejected
- **Given** `sara`
- **When** `place_order(sara, "pizza")`
- **Then** `BadOrder` raised; nothing inserted
- **Verified by:** `test_unknown_dish_is_refused`

### 4.3 Invalid quantity rejected
- **Given** `sara`
- **When** quantity is `0`, `-1`, or `21`
- **Then** `BadOrder` raised
- **Verified by:** `test_bad_quantity_is_refused`

### 4.4 Users only see their own orders
- **Given** `sara` orders `chai`, `ali` orders `naan`
- **When** `orders_of(sara)`
- **Then** dishes list is exactly `["chai"]`
- **Verified by:** `test_users_see_only_their_own_orders`

### 4.5 Status changes persist
- **Given** `sara` places an order
- **When** `set_status(order, "paid")`
- **Then** `orders_of(sara)[0].status == "paid"` from the database
- **Verified by:** `test_status_is_saved`

### 4.6 Lazy iteration and status query (contract for later milestones)
- **Given** orders exist in several statuses
- **When** calling `all_orders()` / `orders_with_status("placed")`
- **Then** `all_orders()` yields `Order` objects lazily (generator) and `orders_with_status` returns matching orders only
- **Verified by:** milestone 6/7 tests and contract below

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | `get_menu() -> dict[str, Dish]`: SELECT `name, price, cook_seconds` from `menu`; return `{row["name"]: Dish(name, price, cook_seconds)}`. | MUST |
| FR-002 | `place_order(user, dish_name, quantity=1) -> Order`: call `get_menu()`; if `dish_name not in menu` raise `BadOrder(f"We do not sell {dish_name}")`. | MUST |
| FR-003 | `place_order`: if not `1 <= quantity <= 20` raise `BadOrder("Quantity must be from 1 to 20")`. | MUST |
| FR-004 | `place_order`: `total = menu[dish_name].price * quantity` — never take price from the caller. | MUST |
| FR-005 | `place_order`: INSERT `(user_id, dish, quantity, total)` with `?` placeholders, default status `placed`; return `Order(id=lastrowid, user_id=user.id, dish=dish_name, quantity=quantity, total=total)`. | MUST |
| FR-006 | `place_order`: log the new order at INFO: `logger.info("Order %s: %s x %s", new_id, quantity, dish_name)` (no secrets). | MUST |
| FR-007 | `orders_of(user) -> list[Order]`: SELECT `* FROM orders WHERE user_id = ?`; return orders for that user only, ordered by insertion/id. | MUST |
| FR-008 | `orders_with_status(status) -> list[Order]`: SELECT `* FROM orders WHERE status = ?`; return list of `Order`. | MUST |
| FR-009 | `set_status(order, status) -> None`: UPDATE `orders SET status = ? WHERE id = ?`; set `order.status = status`; log INFO `"Order %s -> %s"`. | MUST |
| FR-010 | `all_orders() -> Iterator[Order]`: generator yielding one `Order` per row from `SELECT * FROM orders ORDER BY id`. | MUST |
| FR-011 | All SQL uses `?` placeholders. All functions open a session via `with connect() as db:`. | MUST |
| FR-012 | Helper mapping row → `Order` should stay consistent (`Order(id, user_id, dish, quantity, total, status)`). | MUST |

## 5. Non-Functional Requirements

- **Security:** parameterised SQL; server-side price authority; authorization enforced in query.
- **Errors:** only `BadOrder` for user input rule violations; DB errors propagate.
- **Logging:** INFO for order placed and status changes; never log password data.
- **Memory:** `all_orders()` streams via `yield` (no full-table list).
- **Typing:** full type hints using `models.Dish`, `models.Order`, `models.User`.

## 6. Out of Scope

- Payment, cooking, delivery transitions (milestones 5–6 trigger `set_status`).
- Multi-dish orders, order cancellation (bonus).
- Menu management commands (menu is seeded).

## 7. Dependencies & Assumptions

- Milestone 1 `connect()` and milestone 3 `accounts.register` (used by tests fixture).
- Menu seeded rows: chai 80, naan 40, karahi 1200, biryani 350.
- SQLite foreign keys not enforced by default; validation is done in Python per FR-002.
- Order ids auto-increment by INTEGER PRIMARY KEY.

## 8. Definition of Done

- [ ] `uv run pytest tests/test_4_orders.py` → 6 passed cases.
- [ ] `uv run pytest tests/test_1_database.py tests/test_3_accounts.py tests/test_4_orders.py` all pass.
- [ ] `?` placeholders used in every statement containing values.
- [ ] `all_orders()` is a generator (`inspect.isgenerator` true when called).
- [ ] Author can explain why price comes from DB and why `orders_of` filters by user.
