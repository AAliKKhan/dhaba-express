# 007 — Implementation Plan: Report & Commands

**Spec:** `specs/007-report-and-app/spec.md`
**Branch:** `007-report-and-app`

## 1. Approach

Finish `dhaba/report.py` (pure functions over `Iterable[Order]` + JSON file writer) and the four TODO command handlers in `dhaba/app.py`, wiring the already-ready `handle()` dispatcher and `Session` into a complete CLI.

## 2. Files to Change

| File | Symbols | Change |
|---|---|---|
| `dhaba/report.py` | `build_report` | Materialise orders; compute counts, revenue, best seller from delivered only |
| `dhaba/report.py` | `save_report` | `with open(path, "w", encoding="utf-8") as f: json.dump(report, f, indent=2, ensure_ascii=False)` |
| `dhaba/app.py` | `order` | `require_user`, numeric check, `place_order`, formatted reply |
| `dhaba/app.py` | `my_orders` | `require_user`, `orders_of`, formatted lines |
| `dhaba/app.py` | `cook` | `require_user`, `await process_all()`, per-order lines + delivery time |
| `dhaba/app.py` | `report` | `require_user`, `build_report(all_orders())`, `save_report`, formatted summary |
| `dhaba/app.py` | `handle`, `run`, `Session`, `register`, `login`, `menu` | Read-only |

## 3. Design Decisions & Rationale

- **`build_report` materialisation:** `orders` parameter is `Iterable[Order]` and in tests is the generator `orders.all_orders()`. Convert once: `items = list(orders)` and reuse. Avoid consuming twice.
- **Revenue/best seller only from delivered:** `delivered = [o for o in items if o.status == "delivered"]`; `revenue = sum(o.total for o in delivered)`; `sold = Counter(); for o in delivered: sold[o.dish] += o.quantity` (quantity-weighted, because "best seller" is by items sold); `best_seller = sold.most_common(1)[0][0] if sold else None`.
- **`by_status`:** `dict(Counter(o.status for o in items))`. Test asserts `report["orders"] == 2` and `report["revenue"] == 160`; `by_status` checked via dict content equality in manual.
- **`save_report`:** JSON round-trip equality requires standard types only (ints, strings, dicts, `None`). `Counter` converted to plain `dict`. Add `indent=2` for readable `report.json`; ensure ASCII-safe or `ensure_ascii=False` — both load equal.
- **`order` reply format:** deck shows `Order 2: 2 x chai, Rs 160`; test asserts `"Rs 160"`. Build `f"Order {new.id}: {new.quantity} x {new.dish}, Rs {new.total}"`.
- **Quantity check before `int()`:** `quantity.isdigit()` ensures no `ValueError` escape; `"0"` passes digit check then `place_order` raises `BadOrder` for range. Negative numbers fail `isdigit` and become `BadOrder("Quantity must be a number")`.
- **`my_orders` format:** test asserts `"2 x chai"` substring; use `f"{o.quantity} x {o.dish} - Rs {o.total} [{o.status}]"` (or without hyphen); join with newline; `"No orders yet."` when empty.
- **`cook`:** `done, minutes = await process_all()`; lines `f"Order {o.id} {o.dish}: {o.status}"` (deck: `Order 1 karahi: delivered`), plus `f"Delivery time today: {minutes} minutes"`. If `done` empty, still show delivery time or "No waiting orders." — choose `"No waiting orders."` prefix plus time; tests don't cover it.
- **`report`:** save via `save_report(data)` (default `report.json`, git-ignored) then return formatted summary matching deck order: orders, by_status, revenue, best_seller.
- **Do not touch `handle`:** its branches already satisfy `test_wrong_input_never_crashes_the_app`: missing args → `TypeError` → logged and friendly string; unknown command → `"Commands: ..."`; `DhabaError` → `"Sorry: ..."`.

## 4. Error & Logging Behaviour

| Situation | Error raised | Handled where | Log level |
|---|---|---|---|
| Command before login | `LoginRequired` | `handle` → `Sorry: Please log in first` | none |
| Non-numeric quantity | `BadOrder("Quantity must be a number")` | `handle` → `Sorry: ...` | none |
| Unknown dish / bad range | `BadOrder` from `place_order` | `handle` | none |
| Missing arguments (`order`, `menu a b`) | `TypeError` | `handle` `except TypeError` | ERROR with traceback |
| Unknown command | none → returns command list | `handle` | none |
| Unexpected failure | any | `handle` `except Exception` | ERROR with traceback |
| Cash/report actions | — | — | INFO (order placed via orders; cook via async_timer) |

## 5. Security Considerations

- `session.require_user()` is the first statement of every new command → no unauthenticated order/cook/report access.
- `my_orders` uses `orders.orders_of(user)` (SQL-filtered by `user_id`).
- Report is accessible to any logged-in user per course rubric (staff role is bonus).
- No secrets in returned strings; file paths from defaults; UTF-8 explicit.

## 6. Verification

```bash
uv run pytest tests/test_7_app.py -x
uv run pytest tests/test_7_app.py
uv run pytest            # expect 35 passed
uv run main.py           # manual smoke journey
```

Manual journey: `register sara` → `order karahi` → `order chai 2` → `order pizza` → `cook` → `my-orders` → `report` → `quit`; inspect `report.json` and `dhaba.log`.

## 7. Risks & Mitigations

- **Consuming generator twice** → empty second pass; materialise first.
- **Revenue including failed orders** → test fails (expects 160 not 1360); filter delivered.
- **`best_seller` counting rows instead of quantity** → with one dish in tests this passes, but spec wants quantity; implement quantity sum.
- **Crash on non-digit quantity** → check `isdigit()` before `int()`.
- **Forgetting login check** → returns wrong data instead of "log in" message; call `require_user()` first.
- **JSON serialisation error from `Counter`** → convert `by_status` to `dict`.
- **Formatting mismatch** → ensure `"2 x chai"` and `"Rs 160"` substrings present.
- **`report.json` accidentally committed** → already in `.gitignore`; verify `git status`.

## 8. Rollback / Follow-ups

Revert branch commit. After merge, run the final hand-in checklist (README run instructions, `.env` untracked, video/screenshots). Optional bonus branch: `008-bonus-ideas`.
