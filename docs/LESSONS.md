# Attributing a failed attempt

Two executors can share a URI. Even the entire plan can stay identical after
an upgrade. To create a [matching](MATCHING.md) hypothesis, compare the
recorded choice with the exact attempt that ran.

## What to retain

Configure `matching_route` with a protected `report(event, result)` callback
bound to one Reactor stream. Keep each matching report under the stream and
event ID, including competing decisions. Do not overwrite an earlier choice
with the most recent one.

For a fit, the route builds the payload, then calls the reporter before the
grant check or any start. The payload builder must be pure. The report
contains the existing matrix and a new `decision` object with three digests.

| Key | Input |
|---|---|
| `event` | Full event, using the digest stored in `reaction.accepted` |
| `plan` | Complete plan, including URI, mode, cost and payload |
| `choice` | Event scope, complete need, executor ID and exact version |

The caller stores the supplied digests. The executor receives the original
plan shape and payload. The reporter still receives a matrix without a
decision when there is no fit. A report can precede a denial or a lost race.
It does not prove that the executor started.

## Checking a hypothesis

Pass `lesson(receipt, need, executor, readback=lookup)` the original need
and executor. The caller must authenticate the outbox and the independent
report store. The library provides no signing, persistence or trusted
deployment. The tests use local fixtures.

`lookup(stream, event, attempt)` returns a dictionary with these entries.

- `accepted` is the event's original `reaction.accepted` record.
- `started` is the `reaction.started` record for that attempt.
- `receipt` is the current `reaction.receipt` for the attempt. Read the
  latest resolution too. A superseded unknown receipt must be refused.
- `decisions` is a list of all candidate decision objects for that event
  and exact plan in the stream. Include every possible choice when concurrent
  routes or retries produce the same plan. Never select by the proposed
  executor ID or version. If completeness is uncertain, return no evidence.

The three records must agree on identity and sequence order. The exact
receipt, attempt, plan and scope must match. Duplicate identical decisions
are harmless. A conflicting decision, invalid record, missing readback or
unbound historical receipt raises `REACTOR-MATCH`. Preserve the uncertainty.
Do not reconstruct a missing choice from a URI or a field in the payload.

Existing callers of `match` and the executor keep their interfaces.
Callers of the old three-argument `lesson` must add independent readback.
Keep earlier records for inspection. JSON and matching digests alone do
not authenticate a source or authorize execution.

Only a failed or unknown attempt can produce this hypothesis. The cause
remains unknown. A separate verifier still has to confirm a regression run
for the lesson and version before that executor fits again. A lesson never
retries an effect, resolves an event or grants permission.
