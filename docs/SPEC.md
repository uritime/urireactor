# Reactor

One event leads through policy, route and grant to at most one effect and a receipt.
Everything is kept in one SQLite file, so a restart loses nothing.

Status: experimental library. There is no service and no default policy.

## What the caller supplies

| Part | Answer | When it is missing |
|---|---|---|
| `policy(event)` | `allow` or `deny` | gap `reaction.policy` |
| `route(event)` | a plan: `uri`, `mode` (`read` or `execute`), `payload`, `cost` | gap `reaction.route` or `reaction.cost` |
| `grant(event, plan)` | a grant: `id`, `uri`, `mode`, `expires_at` | gap `reaction.grant` |
| `harness(plan, key)` | `{"status": ..., "result": ...}` | see below |

To choose between several executors, build the route with [`matching_route`](MATCHING.md).

If one operation can arrive under several delivery or plan IDs, use the
[protected effect adapter](EFFECTS.md) with a stable owner-issued identity.
Plain `accept` deduplicates only by event ID.

An event is not a permission: a grant inside an event has no meaning. Policy, grants,
the task queue and the executors keep their owners. The reactor calls no language model,
and it needs no polling: sleep until `next_at()` or until a new event.

Harness answers:

- `done`: the effect happened.
- `again`: there was no effect and another attempt makes sense.
- `failed`: there was no effect and another attempt makes no sense.
- An exception or any other answer means that nobody knows.

Return `again` or `failed` only when the target proves that nothing happened. A timeout
is not such a proof.

Three harnesses are included:

- `bus_harness(bus, actor, roles)` calls a URI Bus handler. Only success is a clear answer.
  The bus reports `failed` also when a handler raised after its effect, and a refusal can
  come from a nested call.
- `binding_harness(registry)` calls the capability binding of `tellmesh/uricontrol`. A plan
  whose payload sets `mode` is refused, because that value would replace the granted mode.
- `planfile_harness(planfile, admit)` hands the payload to Planfile as a ticket proposal with
  the label for review. Planfile and Koru then choose the queue and the executor, so the
  reactor has no separate Koru adapter. It needs a Planfile that has
  `planfile.proposals`; 0.1.123 does not. Planfile finds duplicates only among open tickets.
  In a project that is bound to GitHub, a new ticket can be published there as an issue.

## States

| State | Meaning | Next |
|---|---|---|
| `waiting` | due now or at `next_at` | `step` |
| `running` | an executor holds a lease | its answer, or the end of the lease |
| `done`, `denied`, `expired`, `failed` | closed | none |
| `gap` | something needed for the decision is missing | `reopen` with evidence |
| `unknown` | the effect may have happened | `resolve` with evidence |

Rules:

1. The same event id with the same content is accepted once. Other content is refused.
2. An event past `expires_at` is never started. The time is checked again right before the start.
3. An `execute` plan with an unclear result becomes `unknown` and is never tried again
   without evidence. A `read` plan is tried again.
4. If the lease ends first, a later answer is recorded as `reaction.late` and changes nothing.
5. Attempts are limited, with a growing pause between them.
6. The number of starts and their cost are limited in a sliding window for the whole file.
7. After several failures in a row, a circuit breaker stops one target `uri`. After a pause
   it lets one trial through.
8. Each change of state is saved in one transaction with its record.

The lease must be longer than the longest run of the executor. The reactor cannot stop
a running executor. Attempts are counted per event, not per target.

## Records

`reaction.accepted`, `reaction.started`, `reaction.receipt` and `reaction.late` have a
number without holes. `flush(publish)` sends them in order and stops at the first one that
was not delivered. After a crash a record can arrive twice, so a reader drops repeated ids.

A gap is a [URG](https://github.com/wellmanifest/urg) gap record. The tests check it
against a copy of `schemas/gap.schema.json` from revision `d0260e44`.

## Trial with a real executor

`examples/planfile_trial.py` sends three events through URI Bus to Planfile in a temporary
folder. It kills the worker right after the second ticket was created, before the receipt.
The policy, the grant and the events are made up; no model is called.

Result on 2026-12-25 with uribus 0.2.0 and planfile 0.1.129:

| Moment | Event 1 | Event 2 | Event 3 | Tickets |
|---|---|---|---|---|
| after the kill | `done` | `running` | `waiting` | 2 |
| after a restart | `done` | `running` | `done` | 3 |
| after the lease | `done` | `unknown` | `done` | 3 |
| after evidence from Planfile | `done` | `done` | `done` | 3 |

Each event was started once. A run that repeats an unclear effect would show four starts.

## Not done yet

- The benchmark router of `semcod/koru` (`bench-adopt-01`).
- A registry of real executors for [matching](MATCHING.md) (`re-02`), and forecasts (`re-03`).
