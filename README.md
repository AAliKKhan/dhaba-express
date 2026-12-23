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
- 35 tests passing: ![tests](docs/screenshots/tests.png)

## Test it

```bash
uv run pytest                              # all 35 tests
uv run pytest tests/test_1_database.py     # one milestone
```

Needs Python 3.11+ (managed by uv). Weather data: Open-Meteo.com (CC BY 4.0), free for non-commercial use.
The payment company is pretend: no real money moves.

## Project layout

```text
main.py                 entry point
dhaba/                  application package (8 files to complete via TODO markers)
tests/                  35 ready tests, one file per milestone
.specify/
  memory/constitution.md    project constitution (non-negotiable rules)
  templates/                spec / plan / tasks templates
specs/
  000-overview/spec.md      project-wide requirements & architecture
  001..007-*/               per-milestone specs (on their branches / merged as done)
docs/project_requirement.md extracted requirements from course slides 46–60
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
