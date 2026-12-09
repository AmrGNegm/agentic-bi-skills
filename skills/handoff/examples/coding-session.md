# HANDOFF: Sales ETL pipeline - incremental load
Updated: 2026-12-09

## Resume instructions
You are continuing work from an earlier session. Read this whole note first.
If the user says "continue": give a 2-line recap (state + next step), then start the Next step in the same reply.
Otherwise: give the recap and ask whether to continue.
Treat Decisions and Constraints as settled. Do not reopen them unless the user asks.
If a file marked (attach) is missing, ask for it before relying on it.

## Goal
Switch the nightly sales load from full refresh to incremental, for the finance reporting team.

## State
Watermark table and `load_sales.py` incremental logic done (commit `a1c9e42`). Unit tests pass; not yet run against staging.

## Files
- `pipelines/load_sales.py` - main load, incremental branch added
- `sql/watermark.sql` - watermark table DDL
- `tests/test_load_sales.py` - 6 tests, all green

## Decisions (confirmed by the user)
- Watermark column is `modified_at`, not the ID
- Late-arriving rows: re-read a 2-day overlap window

## Constraints
- Python 3.11, no new dependencies
- Must stay idempotent: reruns can't duplicate rows

## Open items
- Staging credentials - user to share via `.env` (`STAGING_DSN`)
- (suggested) Add a row-count check after each load

## Next step
Run `python pipelines/load_sales.py --env staging --dry-run` and compare row counts with the full-refresh output.

## Context to load
- `README.md` sections "Environments" and "Testing"
- Run first: `pip install -r requirements.txt && pytest -q`
