# 005 — Implementation Plan: Payment & Weather Services

**Spec:** `specs/005-services/spec.md`
**Branch:** `005-services`

## 1. Approach

Implement the two TODO functions in `dhaba/services.py`, keeping `call_payment_company` untouched. Payment wraps the pretend call with `asyncio.timeout` and error translation; weather performs one GET through the injected client and has a broad fallback that returns 30.

## 2. Files to Change

| File | Symbols | Change |
|---|---|---|
| `dhaba/services.py` | `take_payment` | Add `async with asyncio.timeout(config.PAYMENT_TIMEOUT)` around `await call_payment_company(order)`; catch `(TimeoutError, ConnectionError)` → `PaymentFailed(order.id) from error` |
| `dhaba/services.py` | `delivery_minutes` | GET weather with `KARACHI` params, `raise_for_status()`, parse precipitation, return 50/30; catch all exceptions → WARNING + 30 |
| `dhaba/services.py` | `call_payment_company`, `KARACHI` | Read-only |

## 3. Design Decisions & Rationale

- **Retry layer:** `@retry(times=3, on=PaymentFailed)` already wraps `take_payment`. Each attempt must raise `PaymentFailed` for the retry to catch it — hence converting both `TimeoutError` (from `asyncio.timeout`) and `ConnectionError` (from the pretend company) into `PaymentFailed`.
- **Timeout per attempt:** `asyncio.timeout` wraps only the payment call; the decorator is outside it, so each retry gets its own timeout window.
- **Monkeypatch compatibility:** reference `config.PAYMENT_TIMEOUT` via the `config` module (already imported as `from dhaba import config`) and `call_payment_company` as a module global so `monkeypatch.setattr(services, "call_payment_company", ...)` and `monkeypatch.setattr(config, "PAYMENT_TIMEOUT", 0.05)` take effect.
- **Weather request:** `response = await client.get(config.WEATHER_URL, params=KARACHI); response.raise_for_status(); data = response.json(); rain = data["current"]["precipitation"]; return 50 if rain > 0 else 30`. Missing keys raise `KeyError`, caught.
- **Fallback catch:** catch `Exception` here deliberately (weather must never break business) and `logger.warning("Weather unavailable, using 30 minutes: %s", error)`. This does not violate the "no bare except" rule because the exception is named and logged.
- **No weather retry:** degrade immediately is the business rule (slide 48/54).

## 4. Error & Logging Behaviour

| Situation | Error raised | Handled where | Log level |
|---|---|---|---|
| Payment `ConnectionError` | `PaymentFailed(order_id)` chained | `@retry` retries; after 3rd attempt propagates to `kitchen.process_order` | WARNING per attempt (from `@retry`) |
| Payment exceeds timeout | `TimeoutError` → `PaymentFailed(order_id)` chained | same as above | WARNING per attempt |
| Weather HTTP 500 / network error | swallowed | `delivery_minutes` returns 30 | WARNING |
| Weather malformed JSON/missing key | swallowed | returns 30 | WARNING |
| No rain / rain | — | returns 30 / 50 | none |

## 5. Security Considerations

- No API keys needed (Open-Meteo free); no secrets in logs.
- Never log order/payment sensitive data beyond order id already in `PaymentFailed`.
- URL and coordinates from config/constants, not user input.

## 6. Verification

```bash
uv run pytest tests/test_5_services.py -x
uv run pytest tests/test_5_services.py
```

Expected: 7 passed (2 payment + 4 weather params + 1? see spec; run to confirm).

## 7. Risks & Mitigations

- **Catching `TimeoutError` wrongly** — Python 3.11 `asyncio.TimeoutError` is an alias of builtin `TimeoutError`; catching `TimeoutError` works.
- **Forgetting `raise ... from error`** → loses cause; include it.
- **Returning 50 on HTTP failure** → tests expect 30; call `raise_for_status()` before parsing.
- **`.get("precipitation")` returns None on missing key** → comparison `None > 0` raises `TypeError`; either it gets caught (returns 30) or check explicitly. Use direct indexing to keep missing-key path caught.
- **Using `.json()["current"]["precipitation"]` when body is `{"surprise": true}`** → `KeyError` caught → 30, matching test.
- **Double retry delay** — `retry` doesn't sleep, so timeout test finishes quickly.

## 8. Rollback / Follow-ups

Revert branch commit. `kitchen.process_order`/`process_all` (milestone 6) consume `take_payment` and `delivery_minutes`.
