# 002 — Decorators

**Milestone:** 2 of 7
**Status:** Approved
**Test gate:** `uv run pytest tests/test_2_decorators.py`
**Constitution refs:** §1 Tests, §3 Logging, §4 Async, §5 Modular

## 1. Purpose

Implement the three cross-cutting decorators in `dhaba/decorators.py` that the rest of the program reuses:

- `@command(name)` — registers CLI command functions in `COMMANDS` (the mini-framework pattern behind `@app.get("/menu")`).
- `@async_timer` — measures and logs duration of async functions without losing metadata.
- `@retry(times, on)` — retries async functions only for expected transient errors.

## 2. Glossary

| Term | Meaning |
|---|---|
| Decorator | Function that receives a function and returns a wrapper |
| `functools.wraps` | Copies `__name__`, `__doc__`, etc. to the wrapper |
| `caplog` | pytest fixture capturing log records |
| Transient error | Error type passed as `on`, worth retrying |

## 3. User Scenarios & Acceptance Criteria

### 3.1 `@command` registers the function
- **Given** `@command("test-hello")` above `def hello(): return "hi"`
- **When** the decorator runs
- **Then** `COMMANDS["test-hello"] is hello` and calling `hello()` still returns `"hi"`
- **Verified by:** `test_command_saves_the_function`

### 3.2 `@async_timer` keeps identity, result and logs time
- **Given** an async `add(a, b)` decorated with `@async_timer`
- **When** awaited with `add(2, b=3)`
- **Then** result is `5`, `add.__name__ == "add"`, and INFO log contains `"add took"`
- **Verified by:** `test_timer_keeps_name_and_result`

### 3.3 `@retry` stops after a success
- **Given** `@retry(times=3, on=ValueError)` on a function failing once with `ValueError` then succeeding
- **When** awaited
- **Then** returns `"ok"` and the function ran exactly 2 times
- **Verified by:** `test_retry_stops_after_a_success`

### 3.4 `@retry` gives up after `times`
- **Given** the same decorator on a function that always raises `ValueError`
- **When** awaited
- **Then** `ValueError` is raised and the function ran exactly 3 times
- **Verified by:** `test_retry_gives_up`

### 3.5 `@retry` does not retry unexpected errors
- **Given** the same decorator on a function raising `KeyError`
- **When** awaited
- **Then** `KeyError` propagates and the function ran exactly 1 time
- **Verified by:** `test_retry_ignores_other_errors`

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | `command(name)` returns a decorator that stores `COMMANDS[name] = func` and returns `func` unchanged. | MUST |
| FR-002 | `async_timer(func)` wraps with `@wraps(func)`; wrapper is `async def (*args, **kwargs)`. | MUST |
| FR-003 | `async_timer` measures elapsed time around `await func(...)`, logs at INFO `"<func.__name__> took <seconds>s"` **even if `func` raises**, and returns the result / re-raises. | MUST |
| FR-004 | `retry(times, on)` returns a decorator whose async wrapper (`@wraps(func)`) attempts the call up to `times` total attempts. | MUST |
| FR-005 | Only exceptions of type `on` are retried; each failure logs a WARNING; non-`on` exceptions propagate on first attempt. | MUST |
| FR-006 | On the final attempt the `on` exception is re-raised unchanged. | MUST |
| FR-007 | Retry must not sleep between attempts unless a spec later requires it (tests expect fast completion). | MUST |

## 5. Non-Functional Requirements

- **Async:** wrappers are `async def` and `await func`; no blocking sleeps.
- **Metadata:** `@wraps` on `async_timer` and `retry` wrappers so `__name__` is preserved.
- **Logging:** use module `logger = logging.getLogger(__name__)`; timer at INFO, retry failures at WARNING; never log secrets.
- **Readability:** three-level closure shape for `retry(times, on)(func)(wrapper)` matches the course slide.

## 6. Out of Scope

- Route matching by path/HTTP method (FastAPI territory).
- Specific retry policies for payment (milestone 5 applies `@retry(times=3, on=PaymentFailed)`).
- Synchronous variants of the decorators.

## 7. Dependencies & Assumptions

- `tests/test_2_decorators.py` imports `COMMANDS, async_timer, command, retry` directly from `dhaba.decorators`.
- Milestone 1 (`connect`) not required by these tests but part of the suite baseline.
- `COMMANDS` dict is already declared and `app.py` uses `COMMANDS` / `handle()`.

## 8. Definition of Done

- [ ] All five test scenarios pass: `uv run pytest tests/test_2_decorators.py`.
- [ ] `async_timer` logs even when the wrapped function raises.
- [ ] `retry` preserves `on` error type and attempt counts exactly.
- [ ] `app.py` can register commands and list them.
- [ ] Author can explain closures, `*args/**kwargs`, and why `@wraps` matters.
