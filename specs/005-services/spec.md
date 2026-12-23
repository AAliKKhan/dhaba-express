# 005 — Payment & Weather Services

**Milestone:** 5 of 7
**Status:** Approved
**Test gate:** `uv run pytest tests/test_5_services.py`
**Constitution refs:** §1 Tests, §3 Graceful degradation, §4 Async (timeouts, retry), §6 Toolchain (httpx2)

## 1. Purpose

Implement the two external-world functions in `dhaba/services.py`:

- `take_payment(order)` — a reliable wrapper around the pretend payment company: at most `config.PAYMENT_TIMEOUT` seconds per attempt, retried 3 times total on failure.
- `delivery_minutes(client)` — fetch live precipitation for Karachi from Open-Meteo and return 50 minutes when it rains, otherwise 30; **never** let a weather problem stop the business.

## 2. Glossary

| Term | Meaning |
|---|---|
| `call_payment_company` | Provided pretend service: ~0.3s normal, 5s when unlucky < 0.1, raises `ConnectionError` when luck > 0.8 |
| `PaymentFailed` | Domain error carrying `order_id` |
| `asyncio.timeout(seconds)` | Context manager cancelling the block after `seconds` → raises `TimeoutError` |
| `@retry(times=3, on=PaymentFailed)` | Decorator from milestone 2 |
| Precipitation | mm of rain in `current.precipitation`; `> 0` means raining |
| `httpx2.AsyncClient` | Async HTTP client (passed in by caller; tests inject `MockTransport`) |

## 3. User Scenarios & Acceptance Criteria

### 5.1 Payment is tried three times then fails
- **Given** `call_payment_company` always raises `ConnectionError`
- **When** `take_payment(ORDER)` is awaited
- **Then** `PaymentFailed` is raised and the payment function was called 3 times (retry works)
- **Verified by:** `test_payment_is_tried_three_times`

### 5.2 Slow payment times out
- **Given** payment takes 10s and `config.PAYMENT_TIMEOUT` is `0.05`
- **When** `take_payment(ORDER)` is awaited
- **Then** `PaymentFailed` is raised after timeout (retried 3× quickly)
- **Verified by:** `test_slow_payment_times_out`

### 5.3 Delivery time depends on weather
- **Given** weather response body:
  - `200 {"current": {"precipitation": 0}}` → `30`
  - `200 {"current": {"precipitation": 2.5}}` → `50`
  - `500 {}` (server error) → `30`
  - `200 {"surprise": true}` (malformed/missing key) → `30`
- **When** `delivery_minutes(client)` is awaited
- **Then** returned minutes match, and errors are swallowed with a WARNING log
- **Verified by:** `test_weather_changes_delivery_time` (4 parametrized cases)

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | `take_payment` stays decorated with `@retry(times=3, on=PaymentFailed)`. | MUST |
| FR-002 | Each attempt runs `await call_payment_company(order)` inside `async with asyncio.timeout(config.PAYMENT_TIMEOUT):`. | MUST |
| FR-003 | `TimeoutError` and `ConnectionError` are converted to `raise PaymentFailed(order.id) from error`. | MUST |
| FR-004 | `config.PAYMENT_TIMEOUT` and `call_payment_company` are resolved at call time (module globals), so tests can monkeypatch them. | MUST |
| FR-005 | `delivery_minutes(client)` sends GET to `config.WEATHER_URL` with `params=KARACHI` (`latitude=24.86`, `longitude=67.01`, `current=precipitation`) and calls `response.raise_for_status()`. | MUST |
| FR-006 | Parse `response.json()["current"]["precipitation"]`; return `50` if `> 0` else `30`. | MUST |
| FR-007 | Any exception while fetching/parsing (HTTP error, connection error, `KeyError`, `TypeError`, `ValueError`, …) logs a WARNING and returns `30`. | MUST |
| FR-008 | `delivery_minutes` never raises. | MUST |
| FR-009 | Do not mutate `KARACHI`; do not create a client inside `delivery_minutes` (client is injected). | MUST |

## 5. Non-Functional Requirements

- **Async:** no blocking calls; calls are `await`ed; per-attempt bound via `asyncio.timeout`; HTTP client is supplied with a timeout by caller (`kitchen.process_all` uses 5s; tests use MockTransport).
- **Resilience:** payment retried up to 3 attempts; weather degrades to 30 minutes with a warning.
- **Error traceability:** `raise ... from error` preserves the cause.
- **Logging:** WARNING on weather failure (message should include context, never secrets); do not log payment internals beyond what `@retry` logs.
- **Testability:** works with `httpx2.MockTransport`; no real network in tests.

## 6. Out of Scope

- The real payment integration and idempotency keys (pretend only).
- The `@retry` implementation itself (milestone 2, already imported).
- Retrying the weather call (deliberately not retried — degrade immediately).
- Choosing coordinates dynamically from user input.

## 7. Dependencies & Assumptions

- Milestone 2 `@retry` and `@async_timer` implemented.
- `dhaba/errors.py::PaymentFailed(order_id)` exists; `dhaba/config.py` has `WEATHER_URL`, `PAYMENT_TIMEOUT`.
- `httpx2` is installed; `MockTransport` API (`httpx2.Response(status, json=body)`) used by tests.
- `services.call_payment_company` is provided and must not be edited.
- Open-Meteo response schema: `current.precipitation` in mm.

## 8. Definition of Done

- [ ] `uv run pytest tests/test_5_services.py` → 7 passed cases (2 payment + 4? tests: 3 payment-ish tests + 4 weather params = 7).
- [ ] Weather failure path verified via the 500 and malformed-body cases.
- [ ] Payment timeout verified with a short monkeypatched timeout.
- [ ] No new dependency; no real network in tests.
- [ ] Author can explain `asyncio.timeout`, `@retry` interaction, and why weather is not retried.
