# Preparing a continuity gap for URI Bus

Use `urireactor.gap_events.prepare_opening` for one still-observed
[monitor gap](monitor.md). It returns an immutable description. Calling
`record()` builds a native `plan.gap.opened` record in memory. Neither
operation publishes, acknowledges, assigns, executes or changes a task.
The monitor does not call this adapter.

```python
from urireactor.gap_events import prepare_opening

opening = prepare_opening(
    snapshot,
    expected_sha256=receipt_pin,
    stream=active_monitor_stream,
    gap_id=selected_gap,
    now=trusted_utc_microseconds,
)
record = opening.record()
```

Obtain the active stream URI, snapshot and canonical
`urireactor.scope_readback.digest(snapshot)` independently from the authenticated
observer. In particular, hashing a supplied file and taking its own stream
as the expected identity would only check internal consistency. Confirm
that this is the latest committed observation for that stream. Use the UTC
clock at collection and repeat the check before any separately authorized
delivery. The description is neither a live handle nor a grant.

## When a record can be prepared

- The snapshot must be current, complete for the selected project and
  bound to the expected inventory stream. An incomplete read elsewhere
  cannot establish anything about the missing project.
- A blocked task or worker waiting for input must identify one repository,
  native ticket, Scope task and revision. The worker signal must still be
  within the original freshness limit. An alias, a missing or invalid
  binding, contradictory state, an expired slot or a disappeared gap stops
  the read with `ValueError`.
- The URG identifier, first frame, clock, target, condition and expected
  evidence must match the original episode. Worktree status, increased
  cycle counters and a successful PR cannot close a gap. An earlier
  proposal may still need reconciliation before the task can proceed.
- The event names the project scope and URG gap. Its context contains the
  continuity target and the SHA-256 digest of the canonical URG record.
  It omits native ticket text, credentials, worker identity, private paths
  and the list of dependent tasks. Retain the monitor receipt privately.
  The fixed actor is a source label. Authenticate it separately.

## Delivery and restart

The optional [URI Bus plan events](https://github.com/uritime/uribus/blob/main/docs/information/plan-events.md)
module must provide `build_plan_event`. Check the actual SDK artifact.
If this import is unavailable, `record()` raises `RuntimeError` without
substituting another format. The monitor and the preparation step still work.

The key is `open:` followed by the URG gap ID. The timestamp is the first
recorded instant of the episode. Later observations of that episode
produce the same event. A new monitor profile has a separate history.
Reconcile an overlapping episode with its owner before changing streams.
Do not infer a new assignment from a new event identifier.

For a permitted private rehearsal, use URI Bus `write_jsonl` and
`DurableSubscriptionStore`. Recover the paired cursor and scope projection
with `restore_plan_projection`, resume unacknowledged records, then fetch
a page. Apply each event with `PlanProjection.apply`. Inspect any rejection
before advancing the cursor. Save the verified state and position together
with `commit_plan_checkpoint`. Serialize consumers of one subscription.
A stop before acknowledgement can replay delivery. A duplicate leaves
one opening in the restored projection.

The native checkpoint test needs the plan event extension and both
checkpoint functions. If the extension is missing the test reports a skip.
The remaining tests check binding, timing, replay identity and the builder
boundary. A local projection is not a protected receipt. Resolution,
reopening and resumption of dependent work require independent evidence
and the owner procedures described in [URG section 7](https://github.com/wellmanifest/urg/blob/main/docs/SPEC.md).
