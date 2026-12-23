# 004 — Tasks: Menu & Orders

**Spec:** `specs/004-orders/spec.md` · **Plan:** `specs/004-orders/plan.md`

- [x] T001 Read `dhaba/orders.py`, `dhaba/models.py`, `dhaba/database.py` schema, and `tests/test_4_orders.py`
- [x] T002 Add private helper `_row_to_order(row)` returning `Order`
- [x] T003 Implement `get_menu()` returning `{name: Dish}`
- [x] T004 Implement `place_order()`: validate dish and quantity with `BadOrder`, compute total from DB price, INSERT with `?`, log INFO, return `Order` with `status="placed"`
- [x] T005 Implement `orders_of()` with `WHERE user_id = ?`, ordered by id
- [x] T006 Implement `orders_with_status()` with `WHERE status = ?`, ordered by id
- [x] T007 Implement `set_status()` updating DB row and mutating the passed `Order`, log INFO
- [x] T008 Implement `all_orders()` as generator (`yield` inside `with connect()`)
- [x] T009 Run `uv run pytest tests/test_4_orders.py -x` → all cases pass
- [x] T010 Run `uv run pytest tests/test_1_database.py tests/test_3_accounts.py tests/test_4_orders.py`
- [x] T011 Verify no f-string SQL and all values parameterised
- [x] T012 Self-review: authorization, price source, ordering by id, no secrets logged
- [ ] T013 Commit on branch `004-orders` and open PR to `main` with spec linked (committed & pushed; PR not opened)
