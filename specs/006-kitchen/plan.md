# 006 — Implementation Plan: Kitchen

**Spec:** `specs/006-kitchen/spec.md`
**Branch:** `006-kitchen`

## 1. Approach

Implement the two TODO coroutines in `dhaba/kitchen.py`. `process_order` is a linear async pipeline with one guarded payment step; `process_all` composes shared concurrency primitives (`Semaphore`, `httpx2.AsyncClient`) and a single `TaskGroup` that starts the weather task and one task per waiting order.

## 2. Files to Change

| File | Symbols | Change |
|---|---|---|
| `dhaba/kitchen.py` | `process_order` | Payment (catch `PaymentFailed`), status updates, stove semaphore, cooking sleep, rider sleep |
| `dhaba/kitchen.py` | `process_all` | Fetch waiting orders/menu, create semaphore + client, TaskGroup with weather + orders, return `(waiting, minutes)` |
| `dhaba/kitchen.py` | imports | Read-only; keep `from dhaba.services import delivery_minutes, take_payment` |

## 3. Design Decisions & Rationale

- **`process_all` shape** (matches slide 55):

  ```python
  @async_timer
  async def process_all() -> tuple[list[Order], int]:
      waiting = orders_with_status("placed")
      menu = get_menu()
      stoves = asyncio.Semaphore(config.STOVES)

      async with httpx2.AsyncClient(timeout=5) as client:
          async with asyncio.TaskGroup() as tg:
              minutes = tg.create_task(delivery_minutes(client))
              for order in waiting:
                  tg.create_task(process_order(order, menu[order.dish], stoves))

      return waiting, minutes.result()
  ```

- **Why catch `PaymentFailed` inside `process_order`:** `TaskGroup` treats any escaping error as fatal and cancels all sibling tasks. Catching it, logging, setting `failed`, and returning keeps other orders alive (spec scenario 6.3).
- **Payment failure containment scope:** `take_payment` already retried 3× internally; `PaymentFailed` reaching `process_order` is final for that order.
- **Stove slot scope:** `async with stoves: await asyncio.sleep(dish.cook_seconds)` ensures only `STOVES` dishes cook simultaneously. `set_status(order, "paid")` before acquiring, `set_status(order, "cooked")` after cooking. The 0.2s rider wait can sit after the semaphore block (frees the stove for the next order while delivering) — total for 4 chai with 2 stoves: two waves of (0.5 + 0.2) ≈ 1.4s, inside (1.1, 1.9).
- **Weather concurrency:** started in the same `TaskGroup` as orders so its latency overlaps cooking; if it raises unexpectedly (spec says `delivery_minutes` never raises), the group would cancel orders — acceptable because milestone 5 guarantees no raise.
- **Monkeypatch targets:** tests patch `services.call_payment_company` (used inside `take_payment`) and `kitchen.delivery_minutes` (module attribute imported into kitchen). Keep the imported name and call `delivery_minutes(client)` directly.
- **Return value:** `waiting` list contains the same `Order` objects mutated by `set_status`; `minutes.result()` is the int delivery time. `@async_timer` preserves metadata via `@wraps`.

## 4. Error & Logging Behaviour

| Situation | Error raised | Handled where | Log level |
|---|---|---|---|
| Payment finally fails | `PaymentFailed` from `take_payment` | caught in `process_order`; status `failed` | WARNING (`logger.warning("Payment failed for order %s", order.id)`) |
| Any unexpected bug in `process_order` | propagates | `TaskGroup` cancels siblings, then `app.handle` catches via `handle` later | `logger.exception` in app |
| Status transitions | — | `orders.set_status` logs | INFO |
| `process_all` duration | — | `@async_timer` | INFO |

## 5. Security Considerations

- No SQL here; all DB access through `orders`.
- Only order id / dish names logged; no secrets or user credentials.
- Weather requires no API key.

## 6. Verification

```bash
uv run pytest tests/test_6_kitchen.py -x
uv run pytest tests/test_6_kitchen.py
```

Expected: 3 passed. Re-run the timing test once to check stability.

## 7. Risks & Mitigations

- **Setting `paid` after acquiring stove** → would not affect timing but violates lifecycle ordering; set right after payment.
- **Putting the whole per-order pipeline under the semaphore** → includes 0.2 rider wait and payment; could push timing near 1.9 or serialize; keep only cooking under the stove.
- **Returning `minutes` task instead of `minutes.result()`** → wrong return type; call `.result()` after the TaskGroup exits.
- **Not catching `PaymentFailed`** → test 6.3 fails with cancelled sibling.
- **Sequential weather await before group** → adds nothing in tests (mocked 30) but violates concurrency intent; start it inside TaskGroup.
- **Accidentally leaving `waiting` stale** → `set_status` mutates objects; don't copy orders.

## 8. Rollback / Follow-ups

Revert branch commit. Milestone 7's `cook` command consumes `process_all()` return tuple.
