# 002 — Implementation Plan: Decorators

**Spec:** `specs/002-decorators/spec.md`
**Branch:** `002-decorators`

## 1. Approach

Implement three functions in `dhaba/decorators.py` using nested function closures. Keep the wrappers async where required; use `functools.wraps` and `time.perf_counter()`.

## 2. Files to Change

| File | Symbols | Change |
|---|---|---|
| `dhaba/decorators.py` | `command` | Return decorator that saves and returns `func` |
| `dhaba/decorators.py` | `async_timer` | Async wrapper with timing in `try/finally`, log INFO, return/re-raise |
| `dhaba/decorators.py` | `retry` | Loop `range(1, times + 1)`; catch `on`; WARNING log; re-raise on last/only non-last? |

## 3. Design Decisions & Rationale

- **`command`:** `def decorator(func): COMMANDS[name] = func; return func` — matches test identity check (`is hello`) and `app.py` expectations that commands keep their original function object.
- **`async_timer` timing in `try/finally`:** guarantees the "took" log on failure too (starter TODO requires it). `time.perf_counter()` gives monotonic timing.
- **Message format:** `f"{func.__name__} took {took:.3f}s"` (or `:.1f`); test only asserts substring `"add took"` in INFO logs.
- **`retry`:** 

  ```python
  def retry(times, on):
      def decorator(func):
          @wraps(func)
          async def wrapper(*args, **kwargs):
              for attempt in range(1, times + 1):
                  try:
                      return await func(*args, **kwargs)
                  except on as error:
                      logger.warning(...)
                      if attempt == times:
                          raise
          return wrapper
      return decorator
  ```

  `except on` is valid because `on` is an exception class. Do **not** catch bare `Exception` — `KeyError` must escape on first try.
- **No backoff sleep:** tests assert attempt counts quickly; adding `asyncio.sleep` would slow the suite and was not requested.

## 4. Error & Logging Behaviour

| Situation | Error raised | Handled where | Log level |
|---|---|---|---|
| Wrapped command call | propagates | caller | none |
| Timer around failing func | original error re-raised | caller | INFO `"<name> took"` |
| `on` error in retry attempt | logged, retried, re-raised on last | caller | WARNING per failure |
| Non-`on` error | propagates immediately | caller | none |

## 5. Security Considerations

- Never log function arguments in `async_timer`/`retry` (could contain passwords in future uses).

## 6. Verification

```bash
uv run pytest tests/test_2_decorators.py -x
uv run pytest tests/test_2_decorators.py
```

Expected: 5 passed.

## 7. Risks & Mitigations

- **Wrong attempt count** → use `range(1, times + 1)` and re-raise when `attempt == times`.
- **`add.__name__` becoming `"wrapper"`** → apply `@wraps(func)`.
- **Swallowing errors after last retry** → explicit `raise` inside `except` on final attempt.
- **Using `Exception` instead of `on`** → `test_retry_ignores_other_errors` fails.

## 8. Rollback / Follow-ups

Revert branch commit. `services.take_payment` (milestone 5) and `kitchen.process_all` (milestone 6) rely on these symbols; do not rename.
