# Ticket 030: Report independent portfolio and queue readiness (re-01)

- **ID**: ticket-030
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

RE-01 / PLF-001 needs a read-only account of local portfolio reads while the
central index is rebuilding. Keep controller and queue observations separate.
SESSION_EXECUTION_AUTHORIZATION covers the application module, tests, usage
notes and a request for protected publication after the coordinating review.
Service access, changes to workers or projects, and dispatch are out of scope.

## Acceptance criteria

- [x] AC-01: Bind externally supplied aggregates to one exact monitor result.
- [x] AC-02: Keep local, controller and central evidence separate and handle missing, conflicting, stale and future observations at microsecond precision.
- [x] AC-03: Demonstrate local reads during a central failure with no project-level inference, service access or execution authority.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
