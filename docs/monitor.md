# Observe project continuity

This foreground command answers three questions for a pinned Scope inventory.

- Which native Planfile tickets match each canonical task, including archived tickets?
- Which project heads, worktrees, worker states, criteria or ticket revisions changed since the previous read?
- Which observations are missing, ambiguous or stale?

Each UTC slot uses one read through the [Reactor](SPEC.md) and a private, local URI Bus handler. The handler cannot dispatch project commands. It never submits proposals, invokes models, changes tickets, takes leases, publishes events to a shared bus or authorizes execution. No service is installed.

## Run a bounded observation

Use a trusted Linux workspace with Git and an approved project environment. The optional packages tested together are `planfile==0.1.129`, `uribus==0.2.0` and `uritime-urtlog==0.4.3`. Run from the checked-out Reactor source with the approved Wellman launcher. Set the following values in the calling environment.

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

Optionally pass `--urtlog-port PORT` for a trusted loopback URTLog REST service. A health check precedes the queries. The observer reads up to ten `completed` stage events per identified repository for the preceding `--max-age` seconds. A page with `more` is a sample. The observer sends no credentials, follows no redirects and records only selected metadata. Each request has a two-second socket timeout and a two-megabyte response limit. The observer may retry a timed-out or reset event query once within the 45-second query budget. `EMPTY` means the query returned no matching records. `NOT_QUERIED` means it was skipped.

URTLog selects overlapping time ranges. The monitor excludes events whose occurrence time falls outside the window, records their count in `outside_cutoff` and retains valid observations on the same page. A completed stage may still carry an unknown or started status.

Planfile must provide proposal validation, project routing, sprint signatures and non-operational reads with index repair disabled. Older clients such as 0.1.123 cannot supply these capabilities. The command reports `UnsupportedPlanfile` before opening the ledger. Install the tested SDK through the project's environment manager. Incompatible environments can run the contract and refusal tests but cannot verify the native integrations.

## Read the result and recover

Use a private state directory owned by the caller with permissions `0700`. Keep the entire directory together. It contains project identities, revisions and operational evidence. Exclude it from publication.

- `monitor.sqlite` holds the Reactor ledger. `bus/` holds the local URI Bus log. `latest.json` is an atomically replaced projection of a committed receipt. A nonblocking lock excludes a second writer.
- Restart with exactly the same arguments. A completed slot reuses its receipt, even if the projection was lost. A new slot compares against the last committed result. Inventory, source, SDK version, workspace, mapping, interval, port or freshness changes require a separate state directory. Retain the old evidence.
- Check `observed_at`, `expires_at`, `changes` and each project state before relying on the file. A rejected or unfinished read may leave an older file in place. The command exits nonzero after any expired cycle, inaccessible project, requested activity error or failed read. The other projects remain visible when one store fails.
- The supported source is an existing local Planfile store read with mirroring disabled, including current and historical sprints. Operational stores and enabled ticket indexes require a separate read adapter. The observer never initializes, migrates or repairs them. A sprint change triggers one re-read.
- `SINGLE` requires a unique native record with a revision, matching projection source, finding ID, proposal ID and deduplication label. Check `same_register`, `same_proposal` and `same_criteria` separately. `checks_needed` lists the remaining checks. Ambiguous and weak matches do not contribute to native status totals.
- `registered` counts Git registrations. A recent board or heartbeat describes the source at its observation time. No signal establishes ownership or permission to take over. OneDev and Validator events require independent review of the exact PR head, base and verdict.

A successful read can report blocked tickets and failed checks. All task effects and rollout evidence remain `UNKNOWN` with `execution_allowed` set to `false`. A native `done` status still needs independent evidence for each acceptance criterion, including an authenticated read of any deployment target. Preserve unknown effects for readback. Never replay a write to discover its result.
