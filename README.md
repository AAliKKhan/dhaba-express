# Dhaba Express

An order system for a small restaurant — the final project of the *Python for FastAPI* course.
Customers register, order food and pay; the kitchen cooks many orders at once; the owner gets a sales report.

Built **Spec-Driven**: every milestone has a spec, a plan, a task list, a branch, and a ready test gate.

## Run it

```bash
uv sync
cp .env.example .env      # Windows: copy .env.example .env
uv run main.py
```

See what the finished program does: `register → order → my-orders → cook → report → quit`.

## Demo

- Full journey transcript: [`docs/DEMO.md`](docs/DEMO.md)
- Order journey screenshot: ![demo](docs/screenshots/demo.png)
- Full suite passing (35 core + 8 bonus): ![tests](docs/screenshots/tests.png)

## Bonus feature

`cancel <order_id>` lets a logged-in customer cancel one of their own **unpaid** (`placed`) orders. It is refused once payment has started; another user's order id gets the same "does not exist" reply as an unknown id. Cancelled orders are skipped by `cook` and excluded from `report` revenue.

- Spec: [`specs/008-bonus-cancel-order/spec.md`](specs/008-bonus-cancel-order/spec.md)
- Tests: `tests/test_8_bonus.py` (8 tests)

Study guide for the viva: [`docs/EXPLAIN.md`](docs/EXPLAIN.md) — function-by-function answers, rubric self-check, and likely questions.

## Test it

```bash
uv run pytest                              # all tests (35 core + 8 bonus = 43)
uv run pytest tests/test_1_database.py     # one milestone
```

Needs Python 3.11+ (managed by uv). Weather data: Open-Meteo.com (CC BY 4.0), free for non-commercial use.
The payment company is pretend: no real money moves.

## Project layout

```text
main.py                 entry point
dhaba/                  application package (8 implemented files)
tests/                  35 ready core tests + tests/test_8_bonus.py (8 bonus tests)
.specify/
  memory/constitution.md    project constitution (non-negotiable rules)
  templates/                spec / plan / tasks templates
specs/
  000-overview/spec.md      project-wide requirements & architecture
  001..007-*/               per-milestone specs (on their branches / merged as done)
docs/project_requirement.md extracted requirements from course slides 46–60
docs/DEMO.md            full order journey transcript; docs/EXPLAIN.md viva study guide
docs/screenshots/       rendered terminal images for the demo and test run
```

## Spec-Driven workflow & branches

1. Read the constitution and your milestone spec.
2. Check out the milestone branch, implement the TODOs, run the milestone test.
3. Open a PR into `main` when the gate is green.

| Branch | Spec | Test gate |
|---|---|---|
| `001-database-connection` | `specs/001-database-connection/` | `tests/test_1_database.py` |
| `002-decorators` | `specs/002-decorators/` | `tests/test_2_decorators.py` |
| `003-accounts` | `specs/003-accounts/` | `tests/test_3_accounts.py` |
| `004-orders` | `specs/004-orders/` | `tests/test_4_orders.py` |
| `005-services` | `specs/005-services/` | `tests/test_5_services.py` |
| `006-kitchen` | `specs/006-kitchen/` | `tests/test_6_kitchen.py` |
| `007-report-and-app` | `specs/007-report-and-app/` | `tests/test_7_app.py` + full suite |
| `008-bonus-cancel-order` | `specs/008-bonus-cancel-order/` | `tests/test_8_bonus.py` |
| `008-hand-in-materials` | `docs/DEMO.md`, `docs/screenshots/` | — (docs only) |

Each milestone branch adds its `spec.md`, `plan.md`, and `tasks.md` under `specs/NNN-<slug>/`.

## Grading (100 + 10 bonus)

| Part | Marks |
|---|---|
| It works (35 tests + run start to finish) | 35 |
| Async | 20 |
| Errors and logs | 15 |
| Security | 15 |
| Explain it | 15 |
| Bonus idea with own test | +10 |

Hand in: GitHub link, README with run instructions, short video/screenshots of one full order; make sure `.env` is not committed.
