# 002 — Tasks: Decorators

**Spec:** `specs/002-decorators/spec.md` · **Plan:** `specs/002-decorators/plan.md`

- [ ] T001 Read `dhaba/decorators.py` and `tests/test_2_decorators.py`
- [ ] T002 Implement `command(name)`: inner decorator stores `COMMANDS[name] = func` and returns `func`
- [ ] T003 Implement `async_timer`: `@wraps(func)` async wrapper, `time.perf_counter()` around `await func`, log INFO `"<name> took <took>s"` in `finally`, return result
- [ ] T004 Implement `retry(times, on)`: three-level closure; loop `1..times`; `except on` logs WARNING; re-raise when `attempt == times`
- [ ] T005 Verify non-`on` errors are not caught
- [ ] T006 Run `uv run pytest tests/test_2_decorators.py -x` → 5 passed
- [ ] T007 Run `uv run pytest` and confirm no regressions in test_1
- [ ] T008 Self-review: `@wraps` present, no bare except, no sleeps added, no secrets logged
- [ ] T009 Commit on branch `002-decorators` and open PR to `main` with spec linked
