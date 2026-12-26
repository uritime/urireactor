# Read a central queue observation

Use a native Monag queue fact alongside the [portfolio read](READINESS.md).
A local portfolio read can succeed while the central ticket index is
rebuilding or the discovery endpoint cannot answer. Keep the results
for the server, pending work and ready work separate.

The consumer accepts the private last-observation document of the
Monag queue checker running with recovery confirmation. The caller
must authenticate the checker, its configuration, scope and output.
Keep the original bytes and independent digest inside that boundary.
A journal line, a service exit status or the existence of a ticket
cannot confirm recovery.

Reading a queue never supplies a grant, a claim, evidence that a
particular worker progressed or permission to replay an effect.

## Input contract

Use the [Monag continuation checker](https://github.com/semcod/monag/blob/main/infra/systemd/check-continuation-snapshot.py)
with the protected deployment's own binding for the `coding-agent`
queue, state `ready`, target `central-coding-agent-ready`,
`--last-observation` and `--confirm-queue-recovery`. Select the expected
endpoint and approved checker version outside the input. Verify the
invocation identity, uninterrupted checker history and the binding to
the correct service. The same labels can appear in another environment.

Supply the complete original UTF-8 bytes and SHA-256 from the trusted
collector, an independent canonical digest of the monitor receipt, and
a positive integer lifetime in microseconds set by local policy. Do
not derive the expected identity from an untrusted file. The adapter
rejects files larger than 16 KiB, duplicate keys, alternate subjects,
unsupported HTTP observations and inconsistent recovery state.

~~~python
from urireactor.queue_readback import queue_observation
from urireactor.readiness import readiness

sample = queue_observation(
    current_bytes,
    expected_sha256=current_pin,
    snapshot_sha256=receipt_pin,
    max_age_us=freshness_limit,
)
view = readiness(snapshot, expected_sha256=receipt_pin, now=clock_us, central=[sample])
~~~

Check both `view["local"]["state"]` and
`view["central"]["coding-agent/ready"]["state"]`. The latter can be
`FUTURE` or `STALE` even with a valid document. Only `CURRENT` reports a
fresh result in the current monitor slot. The original `occurred_at`
sets the observation time. A later `seen_at` on an unchanged incident
or a pending recovery leaves that time and the expiry unchanged.

| Status | Meaning |
| --- | --- |
| `HTTP_503` | A failed ready queue observation with HTTP 503. |
| `UNREACHABLE` | Discovery returned no HTTP status. |
| `HTTP_200` | A successful observation without a checked recovery pair. |
| `READY_CONFIRMED` | Two distinct successful invocations after a recorded failure, checked as described below. |

## Confirm recovery

The native checker retains its original failure on the first successful
probe. The private document then contains `_queue_recovery.pending`.
Retain this intermediate observation inside the collector's existing
evidence store. The second successful probe replaces the pending step.
Only the owner can establish that the two captures are consecutive and
belong to the same uninterrupted history. The documents carry no
signature or sequence proof.

For that transition, pass the preceding document and its independent
pin as `prior` and `prior_sha256` to the same function. Additionally
pass a trusted `predecessor` lookup. The pending
observation must be a successful ready result after the failure. The
new document must identify a later success from another invocation.
Use an in-memory lookup over independently authenticated execution
history. Bind it to this checker, endpoint and collector installation.
For the current invocation ID it returns the immediately preceding
invocation ID. Reject a gap, overlap, reused identifier, ambiguous
ordering or a change of source. Restrict its lifetime to the recovery
episode accepted by the collector. Never populate the lookup from the
two input documents. Their times alone cannot exclude an intervening
failure.

~~~python
sample = queue_observation(
    current_bytes,
    expected_sha256=current_pin,
    snapshot_sha256=receipt_pin,
    max_age_us=freshness_limit,
    prior=pending_bytes,
    prior_sha256=pending_pin,
    predecessor=trusted_run_history.previous_invocation,
)
~~~

The evidence reference becomes
`scope_readback.digest([prior_sha256, expected_sha256])`.
A saved pair can be read again with its original time limits. Keep
both documents private. No invocation ID, task list or diagnostic
text enters the output.

On malformed input or a conflicting pair, the adapter raises
`ValueError`. Keep that channel unconfirmed. Never drop a rejected
predecessor to reinterpret a failed comparison as a recovery. If history is missing or order
cannot be established, omit the pair and lookup at collection time.
In that case, a valid single success can establish
only an HTTP observation. A process exit code cannot replace it.

The adapter performs no I/O. It cannot change a queue, control a
checker, close a gap or resume work. The monitor CLI does not collect
these files.
