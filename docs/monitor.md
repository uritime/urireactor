# Observe project continuity

This foreground command answers three questions for a pinned Scope inventory.

- Which native Planfile tickets match each canonical task, including archived tickets?
- Which project heads, worktrees, worker states, criteria or ticket revisions changed since the previous read?
- Which observations are missing, ambiguous or stale?

Each UTC slot uses one read through the [Reactor](SPEC.md) and a private, local URI Bus handler. The handler cannot dispatch project commands. It never submits proposals, invokes models, changes tickets, takes leases, publishes events to a shared bus or authorizes execution. No service is installed.

## Run a bounded observation

Use a trusted Linux workspace with Git and an approved project environment. The optional packages tested together in CI are `planfile==0.1.131`, `uribus==0.3.0`, `procache==0.2.1` and `uritime-urtlog==0.4.3`. Run from the checked-out Reactor source with the approved Wellman launcher. Set the following values in the calling environment.

| Variable | Meaning |
| --- | --- |
| `INVENTORY` | Absolute directory containing `task-register.json`, `project-planfile-index.json` and the corresponding `github.com` tree. Use an independently verified export. |
| `REGISTER_SHA256` | Trusted digest of the register supplied separately. A matching digest does not authenticate the producer. |
| `WORKSPACE` | Root of the local `owner/repository` primary checkouts. |
| `PRIMARY` | Registered primary checkout of this Reactor repository. |

~~~sh
wellman run --root "$PWD" -- python -m urireactor.monitor \
  --inventory "$INVENTORY" --register-sha256 "$REGISTER_SHA256" \
  --workspace "$WORKSPACE" \
  --state-dir "$PRIMARY/.subactor/recovery/project-observer" \
  --interval 900 --cycles 3 --max-age 1800
~~~

The first read starts immediately. The next two start at the following 15-minute UTC boundaries. One cycle is the default. Choose an interval longer than the worst full scan. Late cycles expose their expiry and missed slots. Signal freshness is measured in seconds.

After confirming a move, add one `--checkout previous/project=current/name` per mapping. The resolver checks each Git and Planfile owner. An organization directory alias must resolve inside the workspace. The report flags aliases for owner confirmation. Repositories without inventory tasks remain visible as `NO_TASKS` and are excluded from ticket and activity queries.

Optionally pass `--urtlog-port PORT` for a trusted loopback URTLog REST service. A health check precedes the queries. The observer reads up to ten `completed` stage events per identified repository for the preceding `--max-age` seconds. A page with `more` is a sample. The observer sends no credentials, follows no redirects and records only selected metadata. Each request has a socket timeout of at most two seconds and a two-megabyte response limit.

The 45-second budget starts before the health check and limits admission of new requests. A socket timeout applies to individual operations, so an in-flight response can finish later. The observer visits eligible repositories serially in inventory order. After the first pass, it retries each timeout or connection reset at most once in the same order, with the original repository and time window. A retry requires two seconds of remaining budget. A malformed response or wrong repository is never retried.

`EMPTY` means the query returned no matching records. `NOT_QUERIED` marks an ineligible repository and `UNAVAILABLE` a failed health check. `BUDGET_EXHAUSTED` means the first request could not start in time. A failed request retains its `READ_ERROR` if no retry fits. Treat all three failure states as missing observations.

URTLog selects overlapping time ranges. The monitor excludes events whose occurrence time falls outside the window, records their count in `outside_cutoff` and retains valid observations on the same page. A completed stage may still carry an unknown or started status.

Planfile must provide proposal validation, project routing, sprint signatures and non-operational reads with index repair disabled. Older clients such as 0.1.123 cannot supply these capabilities. The command reports `UnsupportedPlanfile` before opening the ledger. Install the tested SDK through the project's environment manager. Incompatible environments can run the contract and refusal tests but cannot verify the native integrations.

## Read the result and recover

Use a private state directory owned by the caller with permissions `0700`. Keep the entire directory together. It contains project identities, revisions and operational evidence. Exclude it from publication.

- `monitor.sqlite` holds the Reactor ledger. `bus/` holds the local URI Bus log. `latest.json` is an atomically replaced projection of a committed receipt. A nonblocking lock excludes a second writer.
- Restart with exactly the same arguments. Recovery reads SQLite in descending sequence order until it finds the most recent successful receipt. A completed slot reuses that receipt. A new slot compares against it. The monitor regenerates `latest.json` even if the file was lost, damaged or stale. Inventory, source, SDK version, workspace, mapping, interval, port or freshness changes require a separate state directory. Retain the old evidence.
- The Reactor checks the start time again inside the transaction. If the clock moves back while resolving a valid grant, the event waits until both its slot and any retry delay permit a start. No attempt or budget is consumed. A missing grant still opens a gap.
- Check `observed_at`, `expires_at`, `changes` and each project state before relying on the file. A rejected or unfinished read may leave an older file in place. The command exits nonzero after any expired cycle, inaccessible project, requested activity error or failed read. The other projects remain visible when one store fails.
- The supported source is an existing local Planfile store read with mirroring disabled, including current and historical sprints. Operational stores and enabled ticket indexes require a separate read adapter. The observer never initializes, migrates or repairs them. A sprint change triggers one re-read.
- `SINGLE` requires a unique native record with a revision, matching projection source, finding ID, proposal ID and deduplication label. Check `same_register`, `same_proposal` and `same_criteria` separately. `checks_needed` lists the remaining checks. Ambiguous and weak matches do not contribute to native status totals.
- `registered` counts Git registrations. A recent board or heartbeat describes the source at its observation time. No signal establishes ownership or permission to take over. OneDev and Validator events require independent review of the exact PR head, base and verdict.

A successful CLI read can report blocked tickets and failed checks. All task effects and rollout evidence remain `UNKNOWN` with `execution_allowed` set to `false`. A native `done` status still needs independent evidence for each acceptance criterion, including an authenticated read of any deployment target. Preserve unknown effects for readback. Never replay a write to discover its result.

## Review agent worktrees

Use `agents.items` to see one check per canonical Git registration. The totals
in `agents.bindings` and `summary.agent_checks` count registrations. A ticket
number belongs to its repository and does not identify a Planfile task. A
registration alone says nothing about a live agent.

The monitor reads existing local autonomy boards as data. It never refreshes
them, imports code from other projects or queries a lease controller. A
`MATCH` requires a single registration and recent board entry, matching
project, branch, worktree and lease paths, plus a supported local layout.
The receipt omits paths, branch titles, actors, session IDs, process IDs and
lease credentials. The local head identifies the observed Git registration.
The board does not attest that head or establish current lease ownership.

| Check | Next observation |
| --- | --- |
| `KEEP_OWNER` | The board reports activity or a live lease. Preserve the current writer. |
| `RECHECK_HANDOFF` | Independently check the remote branch, PR, exact head, scope, processes and current lease. Only the owning controller can confirm or perform a fenced transfer under its policy. |
| `CHECK_PUBLICATION`, `CHECK_INTEGRATION` | Follow the protected publication or verify the exact merge and settlement before any cleanup. |
| `REFRESH_BOARD` | A board or ticket entry is absent, invalid, stale or inconsistent over time. Obtain a fresh observation through the trusted owner. |
| `CHECK_REGISTRATION`, `CHECK_PROJECT`, `CONFIRM_OWNER` | Reconcile conflicting or missing registration details, project state or checkout alias. |
| `CHECK_POLICY`, `CHECK_LEASE` | Consult the controller about disabled policy, invalid leases or unknown states. |

`agents.changed_projects` reports changes to registrations, bindings, phases,
states and checks between committed observations. The monitor compares
samples for the same repository and ticket, including the local head and
a digest of the matching branch. A repeated observation adds no evidence
of progress. A regressing time or different readings at the same time cause
`CONFLICT` until a newer observation arrives. The last timestamp and sample
digest survive missing and ambiguous registrations within the freshness window. Check
`changes.missed_slots` separately. No check grants authority to act.

## Inspect continuity gaps

Read `summary.continuity_gaps` and `continuity.items` in the committed projection. Each item includes one local URG gap with a stable first observation, the affected project and the evidence to seek. These observations stay inside the receipt. The observer never creates issues, emits external alerts or grants a worker permission to act.

| Kind | Observation |
| --- | --- |
| `worker-input` | A fresh worker reports a wait for input. A reported ticket number alone cannot identify the task. |
| `worker-state` | A worker reports failure or a block, or the heartbeat is stale, invalid or unrecognized. |
| `worker-lost` | A previously visible signal is missing on a successful project read. The monitor remembers the project through an outage. |
| `task-binding` | A task lacks a unique native record and revision. |
| `task-blocked` | A uniquely identified native task reports a blocker. |
| `project-read`, `activity-read` | A project or requested activity source cannot be read. An unreadable project produces a single project gap. |

An unobserved optional worker, an idle worker and an empty activity query cause no alert on their own. `NO_TASKS` projects are excluded. When a project name cannot form a URG scope, the record belongs to the monitor. Its target digest and the item retain the project identity.

Inspect `observations` for repeated sightings of the same condition and `consecutive` for uninterrupted slots. A missed slot resets the latter. The gap stays immutable for the episode. A changed condition or task revision starts a new record. Disappearance adds the old ID to `no_longer_observed` for one read and never establishes resolution.

The task check `CHECK_WORKER_INPUT` and the `worker-input` gap use the same binding.
A fresh `WAITING_INPUT` signal must identify one native ticket, canonical task and
revision in the owning project. An ambiguous wait or a checkout alias leaves the
gap at project level with no task. Check the worker signal there and verify the
owner before associating it with a task.

Koru may retain the last waiting ticket after the queue changes state. A stale
heartbeat or a different queue state cannot assign an input check. A current
`COMPLETED` checkpoint records the worker's last outcome. Task progress still
requires independent evidence.

On adjacent observations of the same wait, `wait_delta.sample` distinguishes an unchanged sample, a newer sample, a discontinuity or incomplete counters. A missing stagnation count yields `INCOMPLETE`. Only `NEWER` includes the differences in worker cycles and stagnation count. Even advancing counters and a new Git head cannot establish task progress.

Use `dependents` to see all downstream tasks in the pinned register. The list includes paths through completed work and counts each task once. `unfinished_dependents` excludes uniquely bound native tasks marked done. These are structural relationships. Check the actual blockers and evidence before deciding what can proceed.

## Inspect the acceptance criteria

Add `--criteria-sha256 "$CRITERIA_SHA256"` with a separate trusted pin for `walidacja/r64/contract/criterion-inventory.json`. Use a new private state directory for this profile. The observer checks the register digest, complete ordered criteria per task, exact UTF-8 text and hashes. The inventory can contain only unqualified proposals with no profile or authority. A missing, extra or altered criterion stops the read.

Read `summary.criterion_states` for counts by criterion and `summary.reasons` for counts by task. Each task carries the full list of criterion IDs and observations in `review.criteria`. Resolve the reason in this order.

1. `CONFIRM_BINDING` requires an exact owner and a single canonical task with a native revision. Verify any checkout alias separately.
2. `RECONCILE_REVISION` requires a comparison of the native criteria, proposal and source register. An older ticket may already cover some of the work. Preserve its history and use the owning Planfile process with an expected revision for any amendment.
3. `UNQUALIFIED` requires a protected test profile and independent observation. The CLI accepts no proof, signing key, verifier name or executable from the caller or inventory.

### Integrate a protected collector

An embedding service may call `cycle` with the loaded `catalog`, pinned `policy_sha256` and an in-process collector. The service owns authentication and must isolate the collector from the implementation, monitored repositories, events and projection. Never construct collector results by decoding untrusted input into Python data classes.

- The collector's `batch_sha256` must identify an immutable snapshot of the native revisions, protected policy, current targets, evidence and revocations. Recheck it before reusing a result. Changing the batch within one slot conflicts with the original event. A new slot can use another batch. Changing policy or catalog requires a new state directory and independent effect reconciliation.
- `resolve(subject)` supplies the protected `Contract`, including a stable logical effect ID across plan changes, an implementer list and an independent verifier allowlist. It must bind each criterion to its stage, profile, artifact and target. The subject covers the canonical task, ticket, revision, candidate commit, register, proposal and criterion inventory.
- `verified(subject)` must independently authenticate the native evidence, signature, approved identity, exact base and head, target readback, freshness, chronology and revocation status before returning a `Readback`. It must confirm the same native revision is still current. A CI check alone cannot establish a runtime conclusion. Require evidence valid through the end of the observation slot.

| Independent observation | Advisory result |
| --- | --- |
| Missing binding, contradictory result, failed check, unavailable verifier or unknown effect | `HOLD_FOR_READBACK` with no work proposed |
| Confirmed effect with missing proof | `VERIFY_ONLY` for missing checks |
| Confirmed absence of effect with missing proof | `PROPOSE_RESIDUAL` for missing checks |
| All checks verified and effect known | `NO_NEW_WORK` |

### Recover a decision

The monitor keeps the latest authenticated issue time and observation digest for each task and logical effect in `review.effect_watermarks`. A missing collector response, a ticket revision change or an intervening observation of another effect preserves that history. The collector still owns authentication, freshness and revocation checks.

- An earlier observation produces `STALE_READBACK`. Different conclusions at the same issue time produce `CONFLICTING_READBACK`. Replaying either side of the conflict holds the decision until a strictly newer observation arrives.
- A confirmed effect stays protected even when confirmation arrives late. A later claim that the effect never happened produces `CONFLICTING_EFFECT`. These holds leave the criteria unknown and propose no new work.
- The decision ID includes the final action and reason. A renewal with the same contract, effect, conclusions and final decision retains the ID. The ledger records evidence digest changes separately.

### Check a change in a criterion

A verified negative result without a previous success yields `RECHECK_FAILURE`. This includes the first failed read of a new contract. `RECHECK_REGRESSION` means a specific criterion failed after a strictly earlier verified success under the same contract. Both reasons hold the task for independent readback with no remaining work proposed.

- Only the latest committed monitor receipt in the same stream supplies history. The contract digest covers the complete subject, effect, policy, roles and ordered requirements. A changed or unresolved contract drops this comparison history. The effect safeguards above continue independently.
- For each continuously resolved contract, `review.evidence_receipts` binds each evidence digest to the digest of the complete verified envelope. A renewal requires a new digest. Reuse with altered content yields a hold. A tie or conflicting effect cannot establish a regression baseline. The collector must check historical replay across contracts and streams. Size storage for these additional digest pairs per distinct receipt.
- An omitted, unconfirmed or skipped conclusion stays unknown. When a previous confirmed observation is available for that criterion, `prior_evidence` can report `EXPIRED` or `SHORT_WINDOW` for the previous evidence alone. An expired observation cannot prove a new failure.
- `review.criterion_history` retains the last conclusive observation for each criterion and the original evidence pair for an unresolved regression. After the baseline, `changes.regressions` lists newly observed transitions. Repeated failures do not produce a new signal. Slot replay reproduces the committed output. Deduplicate deliveries by signal ID. Another verified success must precede another regression.
- A missed slot, an intervening unknown observation or a gap in validity marks the comparison as interrupted. The previous observation was valid at its own read. No claim is made about the intervening period.

Use the evidence references for an independent review. An actual reopening under [URG section 7](https://github.com/wellmanifest/urg/blob/main/docs/SPEC.md) also requires a previously recorded closure and qualifying new evidence for that same gap in the native event history. This signal cannot create, resolve or reopen a gap. A failure needs regression review and separate authorization. No result grants authority, dispatches work, closes a ticket or promotes a rollout stage.

The tests exercise the real local bus, SQLite and an archived Planfile fixture. Positive verifier results are synthetic. A production collector, independently signed receipts, native compare-and-set admission and an observed 24-hour trial with concurrent workers remain separate deployment requirements.

To show how reliable time forecasts have been, [read a forecast calibration](CALIBRATION_READBACK.md) separately. The monitor does not collect it.
