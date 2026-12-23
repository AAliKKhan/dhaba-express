# Dhaba Express — Demo

One full customer → kitchen → owner journey.

- **journey:** `register sara` → `order karahi` → `order chai 2` → `order pizza` (rejected) → `cook` → `my-orders` → `report`
- **validated by:** `uv run pytest` → **35 passed**
- **screenshots:** [`docs/screenshots/demo.png`](screenshots/demo.png) · [`docs/screenshots/tests.png`](screenshots/tests.png)

> Password input was supplied non-interactively for this capture; every command ran through `dhaba.app.handle` on the real SQLite database, Argon2 hashing, payment retry/weather services, and `report.json`.

```text
Dhaba Express. Type help to see the commands.
> register sara
Password: 
Welcome, sara!
> order karahi
Order 1: 1 x karahi, Rs 1200
> order chai 2
Order 2: 2 x chai, Rs 160
> order pizza
Sorry: We do not sell pizza
> cook
Order 1 karahi: delivered
Order 2 chai: delivered
Delivery time today: 30 minutes
> my-orders
1 x karahi - Rs 1200 [delivered]
2 x chai - Rs 160 [delivered]
> report
orders: 2
by_status: {'delivered': 2}
revenue: 1360
best_seller: chai
```

## What to notice

- Passwords are never stored or echoed; the DB keeps only `$argon2id$...` hashes.
- `order pizza` is refused politely with `Sorry: ...` instead of crashing.
- `cook` processes both orders together, bounded by 2 stoves, then reports the delivery time derived from the weather check.
- `my-orders` lists only `sara`'s own orders.
- `report` counts revenue only from **delivered** orders (1200 + 160 = 1360) and saves the same summary to `report.json`:

```json
{
  "orders": 2,
  "by_status": {
    "delivered": 2
  },
  "revenue": 1360,
  "best_seller": "chai"
}
```

## Tests

```text
...................................                                      [100%]
35 passed in 8.20s
```
