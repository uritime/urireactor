# Conditional evidence on an existing Planfile ticket

A protected verifier can supply an independent observation for a task already in Planfile. Use `urireactor.planfile_evidence` to append a reference to that observation to the same ticket. The monitor remains read-only. Running it, receiving a bus message or creating a local URG gap cannot call this adapter.

## Establish the trust boundary

The owner authenticates the delivery, contract, native store, current source, exact ticket revision, protected policy, evidence envelope, independence, chronology and revocation state. Use [the criterion collector](monitor.md#integrate-a-protected-collector) and [the protected effect ledger](EFFECTS.md). Only use code and callbacks supplied by the protected service. Do not construct a contract, verifier result, target, grant or batch from a message, projection, model response or monitored checkout.

1. Load a pinned inventory and catalog. Use the existing canonical task. Require its exact repository, one ticket, the source proposal and register, ordered criteria, current candidate commit and native updated time. Hold ambiguous checkouts for owner confirmation.
2. Collect an authenticated, independent `Readback` for the protected `Contract`. Its evidence digest must address an immutable envelope. Keep that envelope in the verifier's evidence store. Reject an unpublished policy, an untrusted verifier, incorrect target, stale or conflicting result before preparing any write. The adapter checks consistency of typed results. Authentication and the decision to preserve a failed or incomplete observation remain with the owner.
3. Bind a unique logical effect ID and the original evidence digest. Keep the same batch, store URI and operation identity through restart, regardless of transport ID. A renewal or another piece of evidence needs separate authorization. Never synthesize a fresh observation from an append, Git commit or later monitor scan.
4. Use a protected, already opened native Store. The locator must authenticate the store URI, observed repository, exact candidate commit and physical target independently of the ticket data. Require a unique mapping. Fence the mapping and the target through dispatch. A writable path, a ticket number or a copied store is insufficient. Neither the delivery nor the adapter chooses a filesystem path.

## Integrate a protected worker

The following example assumes the owner has already performed the checks above. It names in-process dependencies supplied by the service. There is no CLI for writing evidence.

~~~python
from urireactor.effects import accept_effect
from urireactor.planfile_evidence import prepare, step_evidence

batch = prepare(task, catalog, contract, verified,
                policy_sha256=protected_policy_digest, store_uri=protected_store_uri)
# The owner persists this immutable batch and binds its intent to the authenticated delivery.
key, accepted = accept_effect(engine, delivery, owner.authenticate_and_resolve_intent)
receipt = step_evidence(engine, owner.policy, owner.verify_batch, owner.locate_target, owner.issue_grant)
~~~

- `verify_batch(intent)` retrieves and revalidates the original protected batch for the next due effect. Do not substitute the last batch received. `locate_target(intent)` returns one `Target(store_uri, repository, candidate_sha, store)` or refuses. Keep the same ledger across workers.
- Both lookups run again after a grant, before a start is committed. Return the same authenticated batch and the same open Store object. A withdrawn batch, changed owner, ambiguous ticket or different target stops admission. A new copy of the exact reference found during that interval only needs readback. The owner still fences competing identity changes during the write.
- `issue_grant(intent, plan)` independently rechecks authority, admission, live binding and the immutable intent digest. Permit only the exact append plan. The grant limits dispatch time. Enforce any stricter commit deadline at the storage boundary. The owner must exclude unfenced writes that can reuse a revision or redirect a store.
- The adapter only uses native conditional append with `expected_updated_at` and a dedicated `reactor_evidence` collection. An SDK lacking the explicit parameter yields a gap. Never retry by dropping the precondition. Qualify the exact SDK build with an atomic native race test. A version number or a compatible signature alone cannot establish those semantics.
- The immutable reference carries the original native subject, criterion IDs and digests of the evidence, policy, verifier, readback and target bindings. It contains no executable instructions, raw evidence, credentials, completion decision or grant. Its key is derived from the canonical task, ticket, logical effect and immutable evidence digest. A new ticket revision caused by appending evidence must never generate a replacement key for that envelope.
- Planfile compares an existing key and its full payload before checking the revision for a new append. Concurrent new writes still require the original revision under the native lock. The adapter never creates tickets, changes their status, queues tasks or attempts automatic reconciliation after a conflict.

## Read back a result

`observe(batch, target)` only reads an independently located, already opened store. A later client can check the same batch after a restart. Read the native ticket again with index repair disabled and compare the complete reference.

| Observation | Interpretation |
| --- | --- |
| `PRESENT` | Exactly one matching reference was observed in the native projection. Independently validate the original envelope and target. |
| `NOT_OBSERVED` | The observation did not find the reference at that revision. This alone cannot authorize a retry. |
| `REVISION_CHANGED`, `CHANGED_DURING_READ` | Reconcile the current task and verify history. Never rebase the original proof onto a new task revision. |
| `WRONG_TARGET`, `WRONG_BINDING`, `CONFLICT`, `UNAVAILABLE` | Hold for an independent read of the owner, native source and exact evidence. |

A successful receipt indicates that the reference was observed. It does not certify the underlying effect, deploy anything or close the task. An exception during append or a lost response leaves the Reactor effect unknown. The observer never calls `resolve`. Require independent fresh proof of the original operation before using the protected recovery path. Preserve the journal and check for other writers, incomplete appends and conflicting projections.

The integration test uses synthetic authority with an isolated native store. On older SDK builds it checks refusal. On a qualified build it appends and verifies the reference with another client. Real signed admission, live service activation and the full concurrent rollout remain deployment responsibilities.
