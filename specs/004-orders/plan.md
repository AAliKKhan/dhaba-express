# 004 — Implementation Plan: Menu & Orders

**Spec:** `specs/004-orders/spec.md`
**Branch:** `004-orders`

## 1. Approach

Fill in the six TODO functions in `dhaba/orders.py` using `connect()` and the dataclasses in `models.py`. Centralise row-to-`Order` mapping in a small private helper `_row_to_order(row)` to keep functions consistent.

## 2. Files to Change

| File | Symbols | Change |
|---|---|---|
| `dhaba/orders.py` | `get_menu` | SELECT menu rows → `dict[str, Dish]` |
| `dhaba/orders.py` | `place_order` | Validate dish + quantity, compute total, INSERT, log, return `Order` |
| `dhaba/orders.py` | `orders_of` | SELECT WHERE `user_id = ?` → `list[Order]` |
| `dhaba/orders.py` | `orders_with_status` | SELECT WHERE `status = ?` → `list[Order]` |
| `dhaba/orders.py` | `set_status` | UPDATE status, mutate object, log |
| `dhaba/orders.py` | `all_orders` | Generator yielding `Order` per row |
| `dhaba/orders.py` | `_row_to_order` (new, private) | Build `Order` from `sqlite3.Row` |

## 3. Design Decisions & Rationale

- **Row mapping helper:** `Order(id=row["id"], user_id=row["user_id"], dish=row["dish"], quantity=row["quantity"], total=row["total"], status=row["status"])` avoids repetition and mistakes.
- **Validation order:** check dish existence first (message mentions dish name), then quantity range (`BadOrder("Quantity must be from 1 to 20")`). Both before any INSERT.
- **Quantity type:** spec assumes an `int`; `app.py` validates numeric text before calling. `place_order` must still enforce the range for direct callers/tests.
- **Price from DB:** `total = menu[dish_name].price * quantity`; `Dish` from `get_menu()`.
- **Insertion:** `cursor = db.execute("INSERT INTO orders (user_id, dish, quantity, total) VALUES (?, ?, ?, ?)", (user.id, dish_name, quantity, total))`; `new_id = cursor.lastrowid`; status defaults to `placed` in schema; return `Order(..., status="placed")`.
- **`orders_of` ordering:** default `SELECT ... ORDER BY id` guarantees `["chai"]` / `["failed", "delivered"]` ordering expected by tests in milestones 4 and 6.
- **`all_orders` inside `with`:** generator keeps the context manager open while yielding; after iteration it commits/closes normally. This streams rows without building a list.
- **`set_status`:** run UPDATE then mutate the passed `order` object (kitchen relies on statuses of the returned `waiting` objects changing). Log INFO `"Order %s -> %s", order.id, status`.
- **Logging:** `logger.info("Order %s: %s x %s", new.id, quantity, dish_name)` — no sensitive data.

## 4. Error & Logging Behaviour

| Situation | Error raised | Handled where | Log level |
|---|---|---|---|
| Unknown dish | `BadOrder(f"We do not sell {dish_name}")` | `app.handle` when via command | none (or debug) |
| Quantity outside 1..20 | `BadOrder("Quantity must be from 1 to 20")` | `app.handle` | none |
| Order placed | — | — | INFO |
| Status changed | — | — | INFO |

## 5. Security Considerations

- Every statement uses `?` placeholders (dish name, status, user id, order id).
- `orders_of` filters by `user_id` in SQL — not by filtering in Python.
- Server-calculated total prevents client-side price tampering.
- Menu guaranteed to exist via `create_tables()`; unknown dish rejected.

## 6. Verification

```bash
uv run pytest tests/test_4_orders.py -x
uv run pytest tests/test_4_orders.py
```

Expected: 6 passed (quantity parametrized 3 cases).

## 7. Risks & Mitigations

- **Missing `ORDER BY id`** → order-dependent assertions in tests could flip; always order by id.
- **Forgetting to mutate `order.status` in `set_status`** → kitchen tests see stale `"placed"`; set attribute after DB update.
- **Generator consumed inside `with` after close** → don't return a cursor after block; yield inside the block.
- **Accidental f-string SQL** → injection test in milestone 3 (login) stays green only with placeholders; keep the rule everywhere.
- **Logging too much** → only id/dish/quantity/status.

## 8. Rollback / Follow-ups

Revert branch commit. Milestones 5–7 consume these functions; keep names/signatures unchanged.
