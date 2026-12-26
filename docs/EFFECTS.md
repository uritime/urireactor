# One operation across multiple deliveries

A webhook, a queue retry and a replacement plan can all refer to the same write. The ordinary Reactor accepts distinct event IDs separately. For a producer with an authenticated, stable operation identity, use `urireactor.effects` from the first delivery. This adapter reuses the [Reactor ledger, retry policy and outbox](SPEC.md).

## Preserve identity

The protected owner allocates a unique, stable URI for one logical effect and binds it to a frozen `EffectIntent`. Use the same ID across transports, plan retries, restarts and workers. A different intended operation needs its own ID even when the executable requests happen to be identical.

| Protected field | What the owner verifies |
| --- | --- |
| `effect_id` | One logical operation for the lifetime of the ledger |
| `scope`, `subject`, `revision` | Canonical project, native ticket identity and exact current revision |
| `source`, `event_type` | Authenticated issuer and permitted delivery type |
| `at`, `expires_at` | Fixed URT instants bounding the intent |
| `policy_sha256`, `profile_sha256`, `artifact_sha256`, `target` | Current policy, test profile, artifact and exact destination URI |
| `plan_sha256` | `plan_digest` of the approved execution URI, mode, cost and complete JSON payload |

The owner authenticates the **whole delivery**, including the association of the delivery ID with this intent. Resolve it from a protected source, independently of event data. Never load an intent, grant or route from user-supplied JSON. A model output, local monitor recommendation or matching digest alone cannot establish trust. Keep credentials, raw messages and private URLs out of intents, plans and results.

## Integrate a worker

Use one dedicated stream and the same SQLite file for all workers processing these effects. The following fragment expects service-owned callbacks, a configured Reactor instance and an existing harness.

~~~python
from urireactor.effects import accept_effect, step_effect

key, disposition = accept_effect(engine, delivery, authenticated_owner.resolve)
receipt = step_effect(engine, policy, approved_route, grant_owner.issue, harness)
state = engine.state(key)
~~~

- `resolve(delivery)` authenticates the delivery and returns an existing `EffectIntent`. It must refuse conflicting reuse of a delivery ID. Unavailable authentication stops intake. The adapter also checks the scope, subject, issuer, type and time window. A delivery cannot extend the approved effect lifetime.
- `policy(intent)` must independently permit or deny the current request. `approved_route(intent)` returns the exact approved execute plan. Keep transport IDs and plan scheduling hints out of its payload.
- `issue(intent, plan)` checks the current protected contract, native revision, authority and revocation state. It returns a live Reactor grant with `id`, `uri`, `mode`, `expires_at` and the independently confirmed `intent_sha256`. Compare the canonical digest of the current protected intent with `intent.digest` before issuing. Never echo a caller-supplied digest as approval. Grant expiry cannot exceed intent expiry. Grants are rechecked on retries.
- The harness receives the stable canonical event key. Use the same key for downstream idempotency where supported. Implement native compare-and-set at the write boundary. An ambiguous timeout or lost answer must stay unclear. Return `again` only with evidence of no effect.
- `step_effect` considers the next due event in the stream. Its return value can refer to an earlier delivery or be `None`. Use `state(key)` and the matching committed receipts to observe this effect. Follow `next_at()` for recovery and backoff. Keep this stream separate from raw `accept` and `step` producers.

Only the protected effect ID determines the canonical event key. All the other fields enter its immutable event body. Repeated deliveries reuse the original event, eligibility, lease, budget and receipt. Changing a bound field under that ID raises a conflict. An unresolved write stays `unknown` across restarts. A new plan ID never clears it. Resolve only after independent, fresh target evidence for the original intent. Confirming absence and allowing a retry additionally requires the worker to be fenced and the owner to permit a new attempt.

## Deployment boundary

For a protected evidence reference on an existing Planfile ticket, see
[conditional evidence](PLANFILE_EVIDENCE.md). The native owner must provide
atomic revision checks, a fenced target and independent readback.

The adapter cannot infer identities for older unkeyed writes. Before migration, stop overlapping writers and reconcile existing effects with the target owner. Preserve the authoritative ledger. Separate databases, recycled effect IDs and independent writers fall outside this guarantee.

The tests use synthetic protected owners, two real worker processes, process loss, an isolated Planfile store and a local URI Bus. They exercise delivery replay and a lost answer after a native proposal. Production authentication, independent evidence and the full concurrent rollout trial require separate verification. No service is installed by this library.
