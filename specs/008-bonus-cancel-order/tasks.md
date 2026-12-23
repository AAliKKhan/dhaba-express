# 008 — Tasks: Bonus Cancel Unpaid Order

**Spec:** `specs/008-bonus-cancel-order/spec.md` · **Plan:** `specs/008-bonus-cancel-order/plan.md`

- [x] T001 Read `dhaba/orders.py`, `dhaba/app.py`, `dhaba/errors.py`, `dhaba/kitchen.py`, `dhaba/report.py`
- [x] T002 Add `cancel_order(user, order_id)` in `dhaba/orders.py`: fetch row by `?`, same `BadOrder` for unknown/not-owner, require `placed`, `set_status(order, "cancelled")`, return order
- [x] T003 Add `@command("cancel")` in `dhaba/app.py`: `require_user`, digit check, call `cancel_order`, return `Order <id> cancelled`
- [x] T004 Create `tests/test_8_bonus.py` with the 8 scenarios from the spec
- [x] T005 Run `uv run pytest tests/test_8_bonus.py -q` → 8 passed
- [x] T006 Run `uv run pytest -q` → 43 passed (35 core untouched)
- [x] T007 Update `README.md`, `.specify/memory/constitution.md` branch map, and `docs/DEMO.md` test count; refresh `docs/screenshots/tests.png`
- [x] T008 Manual check: order → cancel → my-orders → cook → report
- [x] T009 Self-review: ownership error identical, `placed`-only guard, parameterised SQL, no secrets logged
- [x] T010 Commit, push branch, open PR to `main` with spec linked, merge PR
