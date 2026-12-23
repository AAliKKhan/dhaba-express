# 007 — Report & Commands (Complete Application)

**Milestone:** 7 of 7
**Status:** Approved
**Test gate:** `uv run pytest tests/test_7_app.py` then full `uv run pytest` (35 tests)
**Constitution refs:** §1 Tests, §2 Security (authorization), §3 Errors/Logging, §4 Async, §5 JSON/with

## 1. Purpose

Connect all parts and finish the CLI:

- `dhaba/report.py`: `build_report(orders)` summary + `save_report(report, path)` JSON persistence.
- `dhaba/app.py`: implement the four remaining commands — `order`, `my-orders`, `cook`, `report` — with login enforcement and friendly answers, completing the full order journey.

## 2. Glossary

| Term | Meaning |
|---|---|
| Report | Dict with `orders` (count), `by_status`, `revenue`, `best_seller` |
| Revenue | Sum of `total` of **delivered** orders only |
| Best seller | Dish with highest delivered quantity; `None` if none delivered |
| `Session` | Holds `user: User | None`; `require_user()` raises `LoginRequired` |
| `handle()` | Ready dispatcher: looks up command, runs it, turns `DhabaError` into `Sorry: ...` |

## 3. User Scenarios & Acceptance Criteria

### 7.1 Ordering needs login
- **Given** a fresh `Session()` with no user
- **When** `handle(session, "order chai 2")`
- **Then** returned string contains `"log in"` (from `LoginRequired`: "Please log in first")
- **Verified by:** `test_ordering_needs_a_login`

### 7.2 Order from the screen and list own orders
- **Given** logged-in `sara`
- **When** `handle(session, "order chai 2")`
- **Then** reply contains `"Rs 160"`; `handle(session, "my-orders")` contains `"2 x chai"`
- **Verified by:** `test_order_from_the_screen`

### 7.3 Wrong input never crashes the app
- **Given** logged-in `sara`
- **When** sending `"order"`, `"order chai many"`, `"order pizza"`, `"dance"`, `"menu a b"`
- **Then** every reply is a `str` (no exception escapes `handle`)
- **Verified by:** `test_wrong_input_never_crashes_the_app`

### 7.4 Report counts only delivered money and saves JSON
- **Given** `sara` has one delivered order (2 × chai, Rs 160) and one failed order (karahi)
- **When** `build_report(orders.all_orders())`
- **Then** `orders == 2`, `revenue == 160`, `best_seller == "chai"`; `save_report(report, path)` writes JSON that reloads equal to `report`
- **Verified by:** `test_report_counts_only_delivered_money`

### 7.5 Full program runs end-to-end
- **Given** all milestones implemented
- **When** `uv run main.py` and typing `register sara` → `order karahi` → `order chai 2` → `order pizza` → `cook` → `report` → `quit`
- **Then** friendly outputs, delivery time printed, report shown and `report.json` saved, no traceback
- **Verified by:** full `uv run pytest` (35 passed) + manual smoke

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | `build_report(orders: Iterable[Order]) -> dict`: materialise once (`list(orders)`) so generators work; count total orders. | MUST |
| FR-002 | `build_report`: `by_status` = counts per status (use `Counter`, convert to dict). | MUST |
| FR-003 | `build_report`: `revenue` = sum of `total` for orders with `status == "delivered"` only. | MUST |
| FR-004 | `build_report`: `best_seller` = dish with largest delivered **quantity** sum; `None` when no delivered items. | MUST |
| FR-005 | `build_report` returns keys exactly: `orders`, `by_status`, `revenue`, `best_seller`. | MUST |
| FR-006 | `save_report(report, path="report.json") -> None`: write JSON using `with open(path, "w", ...)`; UTF-8; reload must equal `report`. | MUST |
| FR-007 | `order` command: `session.require_user()`; non-digit quantity text → `BadOrder("Quantity must be a number")`; call `orders.place_order(user, dish, int(quantity))`; return text containing order id, quantity, dish and `Rs <total>` (e.g. `Order 2: 2 x chai, Rs 160`). | MUST |
| FR-008 | `my-orders` command: `session.require_user()`; list only this user's orders, one per line, format containing `"<quantity> x <dish>"` (e.g. `2 x chai  Rs 160  [placed]`); empty list → friendly `"No orders yet."`. | MUST |
| FR-009 | `cook` command: `session.require_user()`; `done, minutes = await process_all()`; show each order result (e.g. `Order {id} {dish}: {status}`) and `Delivery time today: {minutes} minutes`; handle zero waiting orders gracefully. | MUST |
| FR-010 | `report` command: `session.require_user()`; `data = build_report(orders.all_orders())`; `save_report(data)`; return multi-line summary with `orders`, `by_status`, `revenue`, `best_seller` values. | MUST |
| FR-011 | Do not modify `handle()`, `run()`, `register`, `login`, `menu`, `Session` (they are ready). | MUST |
| FR-012 | Wrong argument shapes (e.g. `"order"`, `"menu a b"`) must be handled by existing `handle()` `TypeError` branch — no changes needed in `handle`. | MUST |

## 5. Non-Functional Requirements

- **Security:** login required for all personal/cook/report commands; `require_user` first; no secrets in outputs/logs; JSON file written is `report.json` (git-ignored via `*.json`? — wait: `report.json` is explicitly ignored in `.gitignore`).
- **Robustness:** `handle()` catches `DhabaError`, `TypeError` and unexpected errors; commands raise domain errors instead of crashing.
- **Async:** `order`/`my-orders`/`report` are `async def` for interface consistency; DB/JSON operations are quick; `cook` awaits `process_all`.
- **Persistence:** `report.json` saved on every `report`; UTF-8 (`ensure_ascii=False` optional).
- **Readability:** functions short; reuse `orders`, `report` modules; type hints and docstrings kept.

## 6. Out of Scope

- Bonus features (cancel, staff role, lockout, multi-dish, resume) — separate bonus branch.
- FastAPI conversion.
- Modifying existing framework code.

## 7. Dependencies & Assumptions

- Milestones 1–6 implemented; `process_all` returns `(list[Order], int)`.
- `Order` fields: `id, user_id, dish, quantity, total, status`.
- `all_orders()` returns a generator; `build_report` must not assume a list.
- `handle` splits input by whitespace and passes strings; `order` receives `quantity` as text (default `"1"`).
- `report.json` is listed in `.gitignore`.

## 8. Definition of Done

- [ ] `uv run pytest tests/test_7_app.py` → 4 passed.
- [ ] Full `uv run pytest` → 35 passed.
- [ ] Manual smoke: `uv run main.py` full journey works; `report.json` created; `dhaba.log` has entries.
- [ ] `.env` not tracked; no secrets in code/logs.
- [ ] Bonus / hand-in checklist ready (README, video/screenshots).
- [ ] Author can explain every function in the project.
