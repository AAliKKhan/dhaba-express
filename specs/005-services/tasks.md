# 005 — Tasks: Payment & Weather Services

**Spec:** `specs/005-services/spec.md` · **Plan:** `specs/005-services/plan.md`

- [ ] T001 Read `dhaba/services.py`, `dhaba/config.py`, `dhaba/errors.py`, and `tests/test_5_services.py`
- [ ] T002 Ensure `@retry(times=3, on=PaymentFailed)` decorator above `take_payment` remains intact
- [ ] T003 `take_payment`: wrap `await call_payment_company(order)` in `async with asyncio.timeout(config.PAYMENT_TIMEOUT)`
- [ ] T004 `take_payment`: `except (TimeoutError, ConnectionError) as error: raise PaymentFailed(order.id) from error`
- [ ] T005 `delivery_minutes`: `await client.get(config.WEATHER_URL, params=KARACHI)`, `raise_for_status()`, parse `["current"]["precipitation"]`, return `50 if precipitation > 0 else 30`
- [ ] T006 `delivery_minutes`: wrap fetch/parse in `try/except Exception as error`, log WARNING, return 30
- [ ] T007 Run `uv run pytest tests/test_5_services.py -x` → all pass
- [ ] T008 Run `uv run pytest` for regressions in tests 1–4
- [ ] T009 Self-review: no real network in tests, timeouts per attempt, no new dependency, no secret logging
- [ ] T010 Commit on branch `005-services` and open PR to `main` with spec linked
