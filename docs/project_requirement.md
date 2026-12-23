# Final Project — Dhaba Express (Project Requirements)

> Extracted from *Python for FastAPI* slides 46–60.

## Overview (Slide 46)

Build the complete order system of a small restaurant: customers register, order food and pay. The kitchen cooks many orders at once, and the owner gets a sales report.

- **8 files** that you complete, in **7 milestones**
- A real database and live weather data
- **35 ready tests** that tell you when a part works
- Complete program, not a small exercise; about two weeks of work; solo or in pairs; only the student kit.
- The payment company in the project is pretend: no real money moves.

---

## What the Finished Program Looks Like (Slide 47)

The customer types a command. The program does the work and answers in plain words.

- `register` saves the user with a hashed password
- `order` checks the menu and saves the order
- A wrong order gives a friendly message, not a crash
- `cook` pays, cooks and delivers all waiting orders together
- The delivery time comes from the live weather: 50 minutes when it rains
- `report` also saves a JSON file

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
> report
orders: 2
by_status: {'delivered': 2}
revenue: 1360
best_seller: chai
```

---

## The Journey of One Order (Slide 48)

Every order moves through these steps. The status is saved in the database after each one, so you always know where an order is.

1. **placed** — The customer orders. We check the dish and quantity.
2. **paid** — The payment company says yes, in at most 2 seconds.
3. **cooked** — A stove was free. Only two dishes cook at once.
4. **delivered** — The rider arrives. The sale counts in the report.

**What if the payment fails?**
Try again, up to three times. If it still fails, the status becomes `failed`. The other orders continue.

**What if the weather API is down?**
Write a warning in the log and use the normal 30 minutes. A small extra must never stop the business.

---

## The Files and What Each One Does (Slide 49)

| File | Its job | You practise |
|---|---|---|
| `config`, `logs`, `errors`, `models` | Settings, logs, shapes (ready) | Read them first |
| `database.py` | Opens, saves and closes the database | `with`, `yield` |
| `decorators.py` | `@command`, `@async_timer`, `@retry` | Decorators |
| `accounts.py` | Register and log in | Hashing, safe SQL |
| `orders.py` | Menu, orders and their status | Dataclasses, errors, `yield` |
| `services.py` | Payment company and weather API | `httpx2`, timeouts |
| `kitchen.py` | Processes all orders together | TaskGroup, Semaphore |
| `report.py`, `app.py` | Sales report and the commands | JSON, async, `to_thread` |

> Four files and the screen loop in `app.py` are ready. Every other file has TODO comments that say what to write.

---

## Milestone 1: Set Up and Open the Database (Slide 50)

The database file must always be closed, and a half-finished change must be undone.

1. Unzip the kit and open `dhaba-starter`
2. Run `uv sync`
3. Copy `.env.example` to `.env`
4. Read `config`, `logs`, `errors` and `models`
5. Write `connect()` in `database.py`
6. Save on success, undo on error

**Done when:** `uv run pytest tests/test_1_database.py` passes.

```python
@contextmanager
def connect():
    db = sqlite3.connect(config.DB_PATH)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()        # success: save
    except Exception:
        db.rollback()      # error: undo
        raise              # do not hide the error
    finally:
        db.close()         # always
```

> On Windows the copy command is: `copy .env.example .env`

---

## Milestone 2: Write Three Decorators (Slide 51)

The rest of the program uses these three. Write them once, use them everywhere.

- `@command("order")` saves a function under a name, like `@get("/menu")`
- `@async_timer` is your timer with `async def` and `await`
- `@retry` runs a function again when it fails
- After the last try, let the error out

**Done when:** `uv run pytest tests/test_2_decorators.py` passes.

```python
# The shape of @retry. Fill in the middle part.
def retry(times, on):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return await func(*args, **kwargs)
                except on as error:
                    ...    # log it
                    ...    # last attempt? raise again
        return wrapper
    return decorator
```

---

## Milestone 3: Accounts and Passwords (Slide 52)

Customers register and log in. We never store the real password.

- Refuse passwords shorter than 8 characters
- Hash the password, then save name and hash
- The name is already used? Raise `UsernameTaken`
- Wrong name and wrong password give the same message (otherwise attackers learn which names exist)

**Done when:** `uv run pytest tests/test_3_accounts.py` passes.

```python
# Part of login(). The rest is your job.
with connect() as db:
    row = db.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,),
    ).fetchone()

if row is None:
    raise LoginFailed()

try:
    hasher.verify(row["password_hash"], password)
except VerifyMismatchError as error:
    raise LoginFailed() from error
```

> One test tries SQL injection. It passes if you use the question mark. `raise from` keeps the original error in the log.

---

## Milestone 4: Menu and Orders (Slide 53)

Check everything before you save it. Never trust what the user typed.

- `get_menu()` returns dishes by name
- Unknown dish or strange quantity: raise `BadOrder`
- `place_order()` calculates the total and saves the order
- `orders_of()` returns only this user's orders
- `all_orders()` uses `yield`

**Done when:** `uv run pytest tests/test_4_orders.py` passes.

```python
# Check first, save later
menu = get_menu()
if dish_name not in menu:
    raise BadOrder(f"We do not sell {dish_name}")
if not 1 <= quantity <= 20:
    raise BadOrder("Quantity must be from 1 to 20")

total = menu[dish_name].price * quantity
with connect() as db:
    cursor = db.execute(
        "INSERT INTO orders (user_id, dish, quantity,"
        " total) VALUES (?, ?, ?, ?)",
        (user.id, dish_name, quantity, total),
    )
new_id = cursor.lastrowid
```

> The price comes from our database, never from the user. `orders_of` is about authorization: being logged in does not mean you may see other people's data.

---

## Milestone 5: Payment and Weather (Slide 54)

Other companies' services can be slow or broken. Your program must survive that.

- Give the payment at most 2 seconds
- Slow or broken: raise `PaymentFailed`
- `@retry` tries again, three times in total
- Rain above 0 means 50 minutes, otherwise 30
- Any problem with the weather: log a warning and return 30

**Done when:** `uv run pytest tests/test_5_services.py` passes.

```python
@retry(times=3, on=PaymentFailed)
async def take_payment(order):
    try:
        async with asyncio.timeout(
                config.PAYMENT_TIMEOUT):
            await call_payment_company(order)
    except (TimeoutError, ConnectionError) as error:
        raise PaymentFailed(order.id) from error


async def delivery_minutes(client):
    ...    # your turn: use client.get()
```

> `call_payment_company` is ready in the starter. It pretends: sometimes it is slow, sometimes it fails. Without payment there is no order. Without weather there is only a less exact time.

---

## Milestone 6: The Kitchen (Slide 55)

The heart of the project: many orders at the same time, but only two stoves.

- `process_order()` takes one order from `placed` to `delivered`
- Payment failed? Set `failed` and stop, only for this order
- Wait for a stove with `async with stoves`
- Save the status after each step
- `process_all()` starts everything in one TaskGroup

**Done when:** `uv run pytest tests/test_6_kitchen.py` passes.

```python
async def process_all():
    waiting = orders_with_status("placed")
    menu = get_menu()
    stoves = asyncio.Semaphore(config.STOVES)

    async with httpx2.AsyncClient(timeout=5) as client:
        async with asyncio.TaskGroup() as tg:
            minutes = tg.create_task(
                delivery_minutes(client))
            for order in waiting:
                tg.create_task(process_order(
                    order, menu[order.dish], stoves))

    return waiting, minutes.result()
```

> `process_order` must catch `PaymentFailed` itself. If the error leaves the function, the TaskGroup cancels all the other orders.

---

## Milestone 7: The Report and the Commands (Slide 56)

Connect all the parts. After this milestone the program is complete.

- `build_report()` counts money only from `delivered` orders
- Write the commands `order`, `my-orders`, `cook` and `report`
- Each one checks that the user is logged in
- Start it with `uv run main.py` and try to break it

**Done when:** `uv run pytest` passes.

```python
@command("order")
async def order(session, dish, quantity="1"):
    user = session.require_user()
    if not quantity.isdigit():
        raise BadOrder("Quantity must be a number")
    new = orders.place_order(user, dish, int(quantity))
    return f"Order {new.id}: {new.dish}, Rs {new.total}"


# handle() is ready. It works like FastAPI:
# find the function by name, run it, and turn
# DhabaError into a friendly message.
```

> All 35 tests must pass now. The `register`, `login` and `menu` commands are ready as examples. `handle` in `app.py` works like a small web framework: a name comes in, a function runs, an answer goes out.

---

## How the Tests Help You (Slide 57)

A test is code that checks your code. All 35 tests are ready. You do not write them, you make them pass.

- Run the tests of one milestone
- Red? Read the last lines first
- `E` shows what was expected and what your code gave
- Fix one thing, then run again
- Green? Go to the next milestone
- Tip: use `-x` to stop at the first problem

```bash
# One milestone
uv run pytest tests/test_4_orders.py -x

# When something is wrong, you see for example
#   assert order.total == 240
# E assert 80 == 240

# This means: the test wanted 240,
# but your code returned 80.
# Did you forget to multiply by quantity?

# Everything
uv run pytest
```

---

## How the Project Is Marked (Slide 58)

| Part | Full marks when… | Marks |
|---|---|---|
| It works | All 35 tests pass, and the program runs from start to finish | 35 |
| Async | Orders run together, two stoves, time limits, retries | 20 |
| Errors and logs | No crash on wrong input, and a useful log file | 15 |
| Security | Hashed passwords, `?` in SQL, no secrets in code or logs | 15 |
| Explain it | You can explain any function the teacher picks | 15 |
| Bonus | One idea from the next slide, with your own test | +10 |

**Hand in:** a GitHub link, a README that says how to run it, and a short video or screenshots of one full order. Check that `.env` is not in the repository.

> Total is 100, plus 10 bonus marks. You may use AI to learn, but you must understand your own code.

---

## Finished? Make It Bigger (Slide 59)

### Bonus ideas

- Let a customer cancel an order that is not paid yet
- Add a staff account, so only staff can use `cook` and `report`
- Lock an account for a minute after five wrong passwords
- Order several dishes in one order
- Continue orders that stopped halfway because the program closed

### Then it becomes a FastAPI app

- `@command("menu")` becomes `@app.get("/menu")`
- `@command("order")` becomes `@app.post("/orders")`
- Dataclasses become Pydantic models
- `connect()` becomes a dependency with `yield`
- `DhabaError` becomes an exception handler

---

## Best Places to Learn More (Slide 60)

| Topic | Resource | Why it is good |
|---|---|---|
| uv | uv: getting started | Official, short and clear |
| Python basics | The Python tutorial | Official, from the beginning |
| Type hints | FastAPI: Python types | Teaches only what FastAPI needs |
| Decorators | Real Python: decorators | Step by step, many examples |
| Logging | Python: Logging HOWTO | Shows when to use each level |
| Security | OWASP: password storage | The standard to follow |
| Async | FastAPI: async and await | Explains it with a burger story |
| Async tools | Python: coroutines and tasks | Official guide to every tool |
