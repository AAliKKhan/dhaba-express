# 001 — Tasks: Database Connection

**Spec:** `specs/001-database-connection/spec.md` · **Plan:** `specs/001-database-connection/plan.md`

- [ ] T001 Read `dhaba/config.py`, `dhaba/database.py`, and `tests/test_1_database.py`
- [ ] T002 In `dhaba/database.py::connect`, open `sqlite3.connect(config.DB_PATH)`
- [ ] T003 Set `db.row_factory = sqlite3.Row`
- [ ] T004 Inside `try:` add `yield db`, then `db.commit()` after the yield (success path)
- [ ] T005 Add `except Exception: db.rollback(); raise`
- [ ] T006 Add `finally: db.close()`
- [ ] T007 Run `uv run pytest tests/test_1_database.py -x` → 4 passed
- [ ] T008 Run `uv run pytest` and note expected failures for later milestones only
- [ ] T009 Self-review: no `except` swallowing errors, close always runs, no hardcoded path
- [ ] T010 Commit on branch `001-database-connection` and open PR to `main` with spec linked
