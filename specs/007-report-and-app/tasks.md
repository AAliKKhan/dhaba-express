# 007 — Tasks: Report & Commands

**Spec:** `specs/007-report-and-app/spec.md` · **Plan:** `specs/007-report-and-app/plan.md`

- [ ] T001 Read `dhaba/report.py`, `dhaba/app.py`, `dhaba/models.py`, `dhaba/orders.py`, and `tests/test_7_app.py`
- [ ] T002 `build_report`: materialise `items = list(orders)`
- [ ] T003 `build_report`: compute `by_status = dict(Counter(o.status for o in items))`
- [ ] T004 `build_report`: `revenue = sum(o.total for o in items if o.status == "delivered")`
- [ ] T005 `build_report`: `best_seller` from delivered orders weighted by `quantity` (None if none)
- [ ] T006 `build_report`: return dict with keys `orders`, `by_status`, `revenue`, `best_seller`
- [ ] T007 `save_report`: write JSON with `with open(path, "w", encoding="utf-8")` and `json.dump`
- [ ] T008 `app.order`: `require_user()`, check `quantity.isdigit()` else `BadOrder`, call `place_order`, return sentence with id/quantity/dish/`Rs total`
- [ ] T009 `app.my_orders`: `require_user()`, `orders_of(user)`, lines containing `"<quantity> x <dish>"`, friendly empty case
- [ ] T010 `app.cook`: `require_user()`, `done, minutes = await process_all()`, per-order status lines + `Delivery time today: <minutes> minutes`
- [ ] T011 `app.report`: `require_user()`, `build_report(all_orders())`, `save_report`, formatted summary
- [ ] T012 Do not modify `handle`, `run`, `Session`, `register`, `login`, `menu`
- [ ] T013 Run `uv run pytest tests/test_7_app.py -x` → 4 passed
- [ ] T014 Run full `uv run pytest` → 35 passed
- [ ] T015 Manual smoke via `uv run main.py`: register → order → my-orders → order pizza → cook → report → quit
- [ ] T016 Inspect `report.json` and `dhaba.log`; confirm `.env` and artifacts untracked
- [ ] T017 Self-review against constitution Quality Gates (security, errors, logging, async)
- [ ] T018 Commit on branch `007-report-and-app` and open PR to `main` with spec linked
- [ ] T019 Prepare hand-in: README run instructions, screenshots/video, GitHub link
