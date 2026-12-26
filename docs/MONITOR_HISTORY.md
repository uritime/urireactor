# Check a window of observer receipts

Use this check after a restart or before handing a monitor stream to
another observer. A [current last read](MONITOR_STATUS.md) alone cannot
show a missed interval followed by a recovery. Choose the trusted private
directory and stream independently, as for the single receipt check.

~~~sh
wellman run --root "$PWD" -- python -m urireactor.monitor_history \
  --state-dir "$STATE" --stream "$EXPECTED_STREAM" --slots 96
~~~

Choose 1 to 96 UTC slots ending at the newest committed observation.
At a 15 minute interval, 96 slots cover a nominal day. The elapsed time
between observations is usually shorter. A first read part way through
a slot does not cover its beginning. Check the clock, the source of the
stream and its original settings separately.

The command reads SQLite and the latest projection under the monitor's
shared lock. It does not collect data, start a worker or change files.
It compares the stored events, read plans and receipts and checks the
predecessor chain. It cannot authenticate the writer, detect a rollback
of the entire directory or follow a history across stream changes.

| Exit | State | Interpretation |
| --- | --- | --- |
| 0 | CURRENT | The newest receipt is fresh and every requested slot has a complete observation. |
| 1 | DEGRADED | Inspect missing, incomplete and pre-baseline slots. |
| 1 | STALE or FUTURE | The window ends at an old observation or the clock precedes its commit. |
| 2 | BUSY or UNAVAILABLE | The writer holds the lock or a consistent history could not be established. |

Add `complete_slots`, `incomplete_slots`, `unsuccessful_slots`,
`absent_slots` and `before_baseline` to obtain `requested_slots`.
The last field counts slots before the earliest known attempt.
An unsuccessful slot has a local event but no successful receipt.
An absent slot has no event. The counts for project failures, activity
failures and late commits may overlap. Late observations are a subset
of late commits. The retry count excludes the first start in each slot.

A repeated delivery contributes one observation. The report counts
missing slots between observations separately from slots before the
baseline. An inaccessible project, requested activity failure or late
commit makes a slot incomplete. A blocked task or a worker awaiting input
can still be observed successfully.

The read stops at the preceding successful observation or the start of
the ledger. If that requires more than 1024 outbox entries or 64 MiB of
outbox bodies, the result is UNAVAILABLE. Try a shorter window and retain
the original evidence. No earlier success substitutes for a pending tail.

Coverage is a property of the local reads. It cannot establish continuous
process uptime, worker progress, authorized effects, a production soak
or eligibility to execute. Preserve the original ledger for review.
