# Read a forecast calibration

A [calibration](https://github.com/wellmanifest/conversation-protocol/blob/main/docs/FORECAST.md)
says how often the forecast ranges of one kind of work were right. Use this
reader to show that result next to a plan without letting it start or change
work. The function reads no files, calls no model and makes no new estimate.

~~~python
from urireactor.calibration_readback import calibration_observation

view = calibration_observation(
    original_bytes,
    expected_sha256=trusted_pin,
    cohort="review", start="started", end="finished",
    now=clock_us,
    max_age_us=freshness_limit,
)
~~~

## Input

Supply the original UTF-8 bytes and a SHA-256 kept by the trusted store.
Choose the cohort and span from the plan. Never copy them from the record
being checked. `now` and `max_age_us` are integer microseconds from your own
clock and policy.

The reader refuses other fields, duplicate keys, files over 16 KiB, a
different cohort or span, and counts that contradict each other. `measured`
must equal `inside + below + above`. The declared state must match the
minimum of 9 measured cases. When most cases lie on one side of the range,
the middle deviation must have the matching sign. A refused record raises
`ValueError`. Treat its calibration as unknown.

## Result

| Field | Meaning |
| --- | --- |
| `state` | `CURRENT`, `STALE` or `FUTURE`, from the time in the record and your age limit |
| `history` | `usable`, or `insufficient` below 9 measured cases |
| `usable` | True only for a `CURRENT` record with a `usable` history |
| `middle_deviation_seconds` | Observed time minus the middle estimate, or `null` when `usable` is false |
| `counts` | Every case, including unfinished and unmeasured work |
| `execution_allowed` | Always false |

Check `usable` first. A `null` deviation means unknown, never zero. A positive
deviation means that the work took longer than its middle estimate. Read
`open` and `not_completed` as well: abandoned hard work is absent from the
measured times, so the estimates can look better than they are.

## Limits

- The digest binds the bytes. It does not prove who made the record, when the
  forecasts were written, or that work in the cohort is comparable.
- The reader cannot recompute the counts, because the forecasts and outcomes
  stay with their store.
- The monitor CLI does not collect calibrations. No stored forecast changes,
  and no result grants a budget, a lease or permission to run a plan.
