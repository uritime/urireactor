# Taskinity ticket readback and proposal preview

`urireactor.taskinity_readback.preview` checks the native Taskinity ticket and its
history against one independently located Planfile ticket. Use it to decide
whether an existing Scope proposal still needs a review. It cannot run the
task, issue grants, write evidence, change status or create a ticket.

## Trusted inputs

- Load the pinned Scope `Task`, criterion `Catalog` and corresponding original
  proposal. Use the same register, candidate revision and policy as the
  [criterion monitor](monitor.md). Keep the original proposal intact even if
  only one criterion remains.
- Supply a protected `criteria.Subject` and a [native Target](PLANFILE_EVIDENCE.md).
  The owner must authenticate the store URI, physical store, direct project
  checkout, candidate commit and exact ticket revision. Resolve aliases,
  missing bindings, duplicate tasks and amendments before this step.
- Provide the protected collector used by `criteria.decide`. It authenticates
  the full current proof and checks independence, freshness and revocation.
  Supply UTC seconds for `now` and `deadline`. Load the last committed
  `review` for this task, including watermarks and confirmed effects. Pass
  `{}` only for an independently established first observation. Stop when
  prior state is unavailable or untrusted.
- Bind `read(path)` to the owner's authenticated GET transport for the Python
  Taskinity REST API. It receives a relative path under the configured
  `/api/v1` root and returns the HTTP status and original UTF-8 bytes.
  Restrict the endpoint, credentials, project access, redirect policy,
  timeouts and response size at the transport boundary.

```python
from urireactor.taskinity_readback import preview

report = preview(
    task, catalog, proposal,
    target=target, subject=subject, read=protected_get, collector=collector,
    policy_sha256=policy_digest, previous=last_review, now=now, deadline=deadline,
)
```

The two GET paths are `/projects/github.com/{repo}/tickets/{ticket}` and
the same path with `/receipts` appended. Both must return HTTP 200, a true
`ok`, the canonical project and the same ticket and native revision. Read
the original responses before any client normalization. A normalized
`read_receipt` can contain the ID supplied in the request even when the
server sent a different ID.

The adapter compares instants exactly through microseconds, including
the equivalent `Z` and `+00:00` forms. It preserves the native revision in
the subject. Integer revisions from another store cannot establish this
binding. It also checks native status, labels, supplied projection fields
and the recorded change history. Ticket history describes changes. Only
the separate verifier can establish whether an effect occurred.

## Results and limits

A mismatch, malformed input, unavailable SDK or changed native snapshot
raises `REACTOR-TASKINITY`. Stop and re-read. Responses and private text
stay out of the report. The native store is read again after the external
callbacks. Separate reads cannot provide a distributed transaction.

| Independent decision | Result |
| --- | --- |
| `HOLD_FOR_READBACK` | Keep uncertainty, conflict or regression visible. |
| `VERIFY_ONLY` | Seek the missing proof of a known effect. |
| `NO_NEW_WORK` | Preserve completed criteria. |
| `PROPOSE_RESIDUAL` | Only for `NO_EFFECT` and an open ticket, preview the pinned proposal with the SDK. |

The SDK receives `admit(None, [proposal], dry_run=True)`. The preview
contains only a mode, proposal ID and hash. Remaining criteria are in
`report["review"]["remaining"]`. Repeating a preview has no effect on the
queue. A preview is an observation with no execution authority and no
admission receipt. Store any accepted review through the existing protected
monitor process. Never send the result to an execution harness as a grant.

The [effect ledger](EFFECTS.md) and [conditional evidence append](PLANFILE_EVIDENCE.md)
remain separate operations with independent authorization and readback
requirements. A successful preview proves neither support for conditional
writes in the installed SDK nor operation of a deployed service.

## Tests

Run `wellman run --root . -- python -m pytest -q tests/test_taskinity_readback.py`.
The raw-response tests use synthetic GET bodies. The integration tests
seed a single review-only ticket in an isolated native Planfile store and
reopen it to check the result. They require the SDK proposal module.
Authentication, production services and real executor trials are outside
this test.
