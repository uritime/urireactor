# Matching

`urireactor.matching` answers one question: which executor can do this task? It compares the
need with confirmed facts about each executor and returns the whole matrix, not only a winner.

The experimental library uses a caller-supplied registry. See
[executor measurements](EXECUTORS.md) for read-only discovery and the separate API for
reviewed samples. Recalculate measured facts for each need and exact target. No model is
called here.

## Input

A need describes the goal, not a category of tools:

| Field | Meaning |
|---|---|
| `goal`, `type`, `scope` | URI of the goal, kind of task, scope of the work |
| `mode` | `read` or `execute` |
| `capabilities` | URIs of everything the executor must be able to do |
| `max_cost`, `max_seconds` | limits, in whole numbers |

An executor has an `id`, an exact `version`, the target `uri` and a list of `facts`:

| `about` | `of` | `value` |
|---|---|---|
| `capability` | URI of the capability | true or false |
| `permission` | scope | list of modes |
| `cost`, `seconds` | type of the task | whole number, the most it can take |
| `regression` | id of a lesson | true or false |

Each fact also names its `version`, who checked it (`by`), the `evidence` and the time `until`
which it is valid. The caller must verify the evidence before it hands over a fact. This module
does not check signatures.

## Matrix

Each cell is `yes`, `no` or `unknown` with a reason. A fact counts only when somebody other than
the executor checked it, for this exact version, and it is still valid. Checks that contradict
each other are `unknown`. Missing data never counts as `yes`.

| `status` | Meaning |
|---|---|
| `fit` | one executor was chosen |
| `ambiguous` | several fit, and `prefer` (`cost`, `seconds`) does not decide; see `variants` |
| `unknown` | nobody fits yet; `missing` lists what to check |
| `no_fit` | every executor has a confirmed `no`, or there are none |

The order of the list never decides. Wrong input is refused with `REACTOR-MATCH`.

## With the reactor

`matching_route(...)` builds the `route` for `Reactor.step`. Without a choice, the event becomes
the gap `reaction.route` and nothing starts. `report(event, result)` receives the matrix first,
so the caller can store the reason. A `yes` for the permission is not a grant: the reactor still
asks for a grant.

The lease of the reactor must be longer than `max_seconds`.

## After a failure

1. `lesson(receipt, need, executor, readback=lookup)` needs an
   [independent readback of the attempt and decision](LESSONS.md).
   It turns a bound `failed` or `unknown` receipt into a URG gap. Its
   hypothesis says that the executor does not fit this type and scope. The cause stays unknown.
2. The caller stores the lesson and returns it from `lessons()`. The executor then gets a
   `regression` row, also in newer versions, and does not fit.
3. After a regression run checked by somebody else, a `regression` fact closes the row: true lets
   the executor back in, false rules it out.

An `unknown` effect is never repeated by this. The new choice applies only to other events.

## Not done yet

- A deployed, protected registry and independent verification of real executor measurements.
- Forecasts and a comparison of real executors (`re-03`).
