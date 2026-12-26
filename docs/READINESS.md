# Portfolio and queue readiness

A successful [portfolio read](monitor.md) can coexist with a central index
rebuild. Use `urireactor.readiness.readiness` to compare observations in memory.
The function reads no files, probes no services and starts no work. The monitor
continues to produce its existing snapshot independently.

```python
from urireactor.readiness import readiness

view = readiness(snapshot, expected_sha256=trusted_pin, now=clock_us,
                 controller=controller_sample, central=queue_samples)
```

## Bind the read

Pass the complete result of `monitor.cycle` and an independently retained
`scope_readback.digest(snapshot)` from the trusted observer. This is the
canonical JSON digest. Whitespace in a saved file can change its byte digest.
Compute the pin at capture time, before handing the result to other readers.
The digest binds the contents. Authentication of the producer and its
evidence remains the caller's responsibility.

`now` is a nonnegative integer count of microseconds since the UTC epoch.
Use `reactor.micros` to convert a URT instant. Each source supplies its own
observation time and exclusive expiry as canonical URT instants. Preserve the
original observation time when a cache is read again. Narrow any higher
precision interval by rounding the start up and the deadline down.

The function checks the read-only envelope, stream and slot, receipt sequence,
timestamps, distinct repositories and exact project counts. A mismatched pin,
invalid snapshot, invalid clock or unknown central source raises `ValueError`.
The output includes event and receipt identifiers, the digest, separate
observation times and counts. Keep the full input private.

## Supply observations

The optional controller mapping and every member of the central list or tuple
have exactly these common fields.

| Field | Meaning |
| --- | --- |
| `source` | One source from the table below |
| `snapshot_sha256` | The trusted pin for this comparison |
| `evidence_sha256` | SHA-256 of the separately verified source evidence |
| `observed_at`, `expires_at` | Time of the actual check and its policy deadline |
| `status` | An observed result allowed for this source |

| Source | Accepted statuses |
| --- | --- |
| `willman.observation-cycle/v1` | `ok`, `degraded`, `stale` |
| `planfile/ready` | `HTTP_200`, `HTTP_503`, `UNREACHABLE` |
| `coding-agent/pending` | The HTTP and transport states above plus `PENDING_CONFIRMED` |
| `coding-agent/ready` | The HTTP and transport states above plus `READY_CONFIRMED` |

For the controller also supply nonnegative integers `pending_count`, `blockers`,
`sources` and `unhealthy_sources`, and the boolean `backpressure_active`. Count
at least one source. Use the controller's assessment of its cycle and retain
the age limit from its policy. Each source can have an older observation.
The aggregate describes the observer globally. Omit incident bodies, ticket
identifiers and free text.

For the central service select one observation per source. Repeating the same
sample is harmless. Different samples for one source yield `CONFLICT`. Keep
each HTTP result at its own level. Use `PENDING_CONFIRMED` only after the
watchdog verifies the pending response. Use `READY_CONFIRMED` only after the
independent queue check confirms recovery, including both required samples
after a failure. A successful service exit alone can also record a failed
probe. `UNREACHABLE` leaves the server response unknown.

## Interpret the result

Check each channel's `state` before using its `status`. Only `CURRENT` carries
fresh evidence. Missing, malformed, contradictory, future and expired
observations appear as `MISSING`, `INVALID`, `CONFLICT`, `FUTURE` and `STALE`.
Central samples from a previous monitor slot are stale for this comparison.
A longer-lived controller cycle may predate the slot.

`LOCAL_READS_AND_CENTRAL_FAILURE` requires a current monitor result with at
least one `READ`, all other projects `READ` or `NO_TASKS`, and a current
`HTTP_503` from at least one central source. The controller is independent.
For example, the read can finish at 12:00 and the failure can arrive at
12:06 in one slot. Their timestamps do not establish simultaneous failure
or causation. A null signal leaves that combination unproven.

The view never changes a project, task, queue or lease. It makes no claim
about URTLog completeness, worker progress or the outcome of an earlier
effect. `execution_allowed` is always false.

For the ready queue, [read the pinned Monag observation](QUEUE_READBACK.md)
and retain the intermediate pending result when checking recovery.
