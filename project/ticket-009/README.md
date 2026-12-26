# Ticket 009: Replace positional ?1 sqlite placeholder for Python 3.14 compatibility

- **ID**: ticket-009
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Replace the numbered SQLite placeholder (`?1`) in `Reactor.step()` (`src/urireactor/reactor.py`) with unnamed `?` placeholders and bind `(now, now)` so the query emits zero `DeprecationWarning`s today and avoids `sqlite3.ProgrammingError` starting with Python 3.14.

`SESSION_EXECUTION_AUTHORIZATION`: Autonomous continuation (`"kontynuuj"`) fixing a verified Python 3.14 compatibility defect in `uritime/urireactor` (Atlas r6.4 audit follow-up). Protected publication only.

## Acceptance criteria

- [x] AC-01: `src/urireactor/reactor.py` uses unnamed `?` placeholders with `(now, now)` in `Reactor.step()`.
- [x] AC-02: `tests/test_reactor.py` verifies zero `DeprecationWarning`s during `step()`, and the suite passes with zero warnings.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 51 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
