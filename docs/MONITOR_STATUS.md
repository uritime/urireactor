# Read the monitor after an interruption

Use this command to check a [local observation](monitor.md) without
starting a collection. A monitor writer can exit after committing its
SQLite transaction and before replacing the projection. Another observer
can also hold a file from a different stream.

Choose the private state directory and stream independently from a known
monitor run. The stream is the prefix of a trusted receipt identifier
up to its last colon, excluding the colon and sequence number. Keep the
original interval and inventory settings with the run record. Do not
derive the expected stream from a file being checked.

~~~sh
wellman run --root "$PWD" -- python -m urireactor.monitor_status \
  --state-dir "$STATE" --stream "$EXPECTED_STREAM"
~~~

The reader takes the existing monitor lock in shared mode without waiting.
It compares the newest outbox entry with its native event, read plan,
reaction state and the complete contents of `latest.json`. It never falls
back to an earlier success. It reads no project, controller or queue, and
does not initialize the Reactor or repair missing files.

| Exit | Result | Meaning |
| --- | --- | --- |
| 0 | `CURRENT` | Matching current receipt with complete project and requested activity coverage and no reported missed slot since the preceding success. |
| 1 | `STALE`, `FUTURE` or `DEGRADED` | Inspect the clock, previous missed slots and coverage. A new slot does not imply a failed worker. |
| 2 | `BUSY` or `UNAVAILABLE` | A writer holds the lock, or no matching result can be established. Check the observer and its owner before any recovery. |

A baseline has no preceding comparison. A repeated read keeps the same
receipt. The reported `snapshot_sha256` is the canonical snapshot digest
for read-only consumers such as [registration checks](REGISTRATIONS.md).
Use the matching projection and recheck its validity at consumption time.
Availability is bounded by the original UTC slot. Never refresh the
observation time on a retry.

The trusted inputs are an owner-controlled local Linux directory, the
monitor's normal SQLite rollback journal configuration, an independently
selected stream and the local clock. The lock coordinates cooperating
monitor processes. Matching files alone cannot authenticate a producer,
detect a wholesale rollback or prove an observer is still running.
A current result can include open gaps and unknown criteria. It confers
no lease, assignment, approval, effect retry or deployment authority.
