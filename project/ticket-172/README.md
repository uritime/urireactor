# Ticket 172: Observe matching terminal workspace transitions only with verified unchanged content

- **ID**: ticket-172
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-31

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION under the owner's request to diagnose and
repair blocked autonomous delivery in the packages that own it and request
independent publication. Two verified workspace issues reached the same
terminal state as their tickets while their generated content stayed intact.
The current policy repeatedly flags both transitions as conflicting edits.

Limit this change to the pure reconciliation decision and its tests. The
adapter must still verify the binding and the unchanged generated projection.
No ticket, provider, worker, deployment or approval changes are authorized by
this policy.

## Acceptance criteria

- [x] AC-01: Observe simultaneous matching completion or cancellation only
  when the caller verifies the exact prior projection is unchanged.
- [x] AC-02: Retain the existing decision without explicit evidence, on
  conflicting edits, during active work and on uncertain identity or delivery.
- [x] AC-03: Keep the observation compatible with existing callers and prove
  the new evidence never requests a write.

## Local verification

The full Python 3.12 suite passed all 452 tests with the optional SDK.
An offline comparison preserved 43,008 existing policy inputs. Across
172,032 evidence variants, only matching completion and cancellation
changed from conflict to observation. No new write action was selected.
A paired replay observed both unchanged projections and held the edited one.
Release, runtime adoption and independent validation are separate steps.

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
