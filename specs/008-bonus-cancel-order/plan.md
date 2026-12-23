# 008 — Implementation Plan: Bonus Cancel Unpaid Order

**Spec:** `specs/008-bonus-cancel-order/spec.md`
**Branch:** `008-bonus-cancel-order`

## 1. Approach

Add one domain function `cancel_order(user, order_id)` in `dhaba/orders.py` and one CLI command handler `cancel` in `dhaba/app.py`. Reuse `_row_to_order` and `set_status`; add no schema, dependency, or changes to `kitchen.py` / `report.py` (their existing filters already exclude `cancelled`).

## 2. Files to Change

| File | Symbols | Change |
|---|---|---|
| `dhaba/orders.py` | `cancel_order` (new) | SELECT by id; validate owner + `placed`; `set_status(order, "cancelled")`; return order |
| `dhaba/app.py` | `cancel` (new `@command`) | `require_user`, digit check, call `cancel_order`, return confirmation |
| `tests/test_8_bonus.py` | new file | 8 tests covering scenarios 8.1–8.8 |
| `README.md` | Test it / Demo | mention bonus command and 35 core + bonus tests |
| `.specify/memory/constitution.md` | Branch map | add bonus branch row |
| `docs/DEMO.md` | Tests note | reflect full suite count (43) |

## 3. Design Decisions & Rationale

- **Ownership before status:** `order.user_id != user.id` → `BadOrder(f"Order {order_id} does not exist")`, identical to unknown id, so attackers cannot probe other users' order ids. `orders_of()` already filters by user for listing.
- **State guard:** only `order.status == "placed"` is cancellable. Payment retries happen inside `cook`; once status becomes `paid` (or `failed`/`cooked`/`delivered`) cancellation is refused. `failed` not cancellable to keep scope minimal.
- **No changes to `process_all` / `build_report`:** `orders_with_status("placed")` excludes cancelled; report filters `status == "delivered"` for revenue/best seller and counts `by_status` via `Counter`, so `cancelled` appears in counts only. Tests prove this.
- **Reuse `set_status`:** persists with parameterised `UPDATE`, mutates object, logs INFO — no duplicate SQL.
- **Command validation mirrors `order`:** `require_user()` first; `isdigit()` check keeps `BadOrder` instead of `ValueError`; missing arg triggers existing `handle()` `TypeError` branch.
- **No migration:** `status TEXT` stores any label; `cancelled` is the sixth status.

## 4. Error & Logging Behaviour

| Situation | Error raised | Handled where | Log level |
|---|---|---|---|
| Cancel without login | `LoginRequired` | `handle` → `Sorry: Please log in first` | none |
| Missing order id (`cancel`) | `TypeError` | `handle` TypeError branch | ERROR with traceback |
| Non-numeric id | `BadOrder("Order id must be a number")` | `handle` → `Sorry: ...` | none |
| Unknown id / someone else's order | `BadOrder(f"Order {id} does not exist")` | `handle` | none |
| Order already paid or later | `BadOrder("Only unpaid orders can be cancelled")` | `handle` | none |
| Cancellation succeeds | — | — | INFO `"Order <id> -> cancelled"` via `set_status` |

## 5. Security Considerations

- Only the owning user can cancel; identical not-found error avoids enumeration.
- No secrets or passwords in errors/logs.
- Parameterised SQL only (`?`).
- State transition guard prevents cancelling orders that may have been paid.

## 6. Verification

```bash
uv run pytest tests/test_8_bonus.py -q     # 8 passed
uv run pytest -q                           # 43 passed
```

Manual smoke (after login as sara): `order chai 2` → `cancel 1` → `my-orders` shows `[cancelled]` → `cook` reports no waiting order/delivery time → `report` shows revenue 0 and `orders: 1`.

## 7. Risks & Mitigations

- **Leaking other users' order existence** → same message for unknown and not-owned.
- **Cancel after payment** → strict `placed` guard; test with `set_status(order, "paid")`.
- **Cancelled order leaking into kitchen/report** → existing filters + tests 8.2/8.8; don't modify those modules.
- **Boolean passing for id** — command rejects non-digit text; internal callers pass ints.
- **Core tests changing** → only append `tests/test_8_bonus.py`; core 35 untouched.

## 8. Rollback / Follow-ups

Revert the branch commit (delete `orders.cancel_order`, `app.cancel`, bonus test and docs edits). Other bonus ideas can reuse the same pattern in separate branches.
