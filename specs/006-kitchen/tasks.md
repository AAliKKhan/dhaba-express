# 006 — Tasks: Kitchen

**Spec:** `specs/006-kitchen/spec.md` · **Plan:** `specs/006-kitchen/plan.md`

- [x] T001 Read `dhaba/kitchen.py`, `dhaba/services.py`, `dhaba/orders.py`, and `tests/test_6_kitchen.py`
- [x] T002 `process_order`: `try: await take_payment(order)` / `except PaymentFailed:` log warning, `set_status(order, "failed")`, `return`
- [x] T003 `process_order`: on success `set_status(order, "paid")`
- [x] T004 `process_order`: `async with stoves: await asyncio.sleep(dish.cook_seconds)`; `set_status(order, "cooked")`
- [x] T005 `process_order`: `await asyncio.sleep(0.2)`; `set_status(order, "delivered")`
- [x] T006 `process_all`: `waiting = orders_with_status("placed")`, `menu = get_menu()`
- [x] T007 `process_all`: `stoves = asyncio.Semaphore(config.STOVES)`
- [x] T008 `process_all`: `async with httpx2.AsyncClient(timeout=5) as client:` → `async with asyncio.TaskGroup() as tg:` start `delivery_minutes(client)` task and a `process_order` task per waiting order
- [x] T009 `process_all`: `return waiting, minutes.result()`
- [x] T010 Run `uv run pytest tests/test_6_kitchen.py -x` → 3 passed; run timing test twice for stability
- [x] T011 Run `uv run pytest` and confirm only `test_7_app.py` failures remain
- [x] T012 Self-review: `PaymentFailed` contained, semaphore only around cooking, weather in TaskGroup, no blocking calls
- [ ] T013 Commit on branch `006-kitchen` and open PR to `main` with spec linked (committed & pushed; PR not opened)
