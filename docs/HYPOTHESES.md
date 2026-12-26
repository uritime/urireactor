# Reviewing a dependency after a failed attempt

A [lesson](LESSONS.md) names an exact failed or uncertain attempt. For
example, a worker that lost a reply might have a version mismatch or a
transport failure. Test one explanation in the same environment and retain
the alternative. A test of fit cannot identify which operation took effect.

`urireactor.hypotheses.advice` reads reviewed results and returns a dependency
order and a separate, optional research priority. It has no transport, store,
executor or signing key. It leaves the original receipt and gap unchanged.
An uncertain effect still needs independent readback under [effects](EFFECTS.md).

## Prepare the review outside the Reactor

The trusted caller fixes the following inputs before collecting evidence.

1. Select the current project scope, full Git source revision and exact
   [URG](https://github.com/wellmanifest/urg/blob/main/docs/SPEC.md) gap.
   Use native `validate_gap` and check its revision history, environment and
   address. A boolean hypothesis supplies the prediction. The opposite value
   is its falsifier. A gap without this prediction needs research first.
2. Build a `Hypothesis` from the owner's pinned test. Use a distinct URN,
   one digest for the decision context across projects, the test digest,
   the native gap digest and independent producer and checker URIs. The
   test must define which observation would support that particular edge.
   Identify both ends by URI, give the relation and name at least one
   alternative explanation by URI. Include a priority ID only when the
   priority owner has explicitly mapped it to this hypothesis.
3. At the protected boundary, authenticate the evidence, its completeness,
   the sources and the evaluation time. Reject reused identities, including
   aliases of the producer or executor. Call native `review_hypothesis` for
   this revision, with the caller's accepted sources and explicit `as_of`.
   Use the native rules for intervals, regions, units and typed conditions.
   Keep the returned prior and late evidence separate. A retrospective
   association is not a forecast.
4. For exactly the IDs in the two returned lists, form a sorted tuple of
   `(id, source, digest)` tuples from the validated evidence. The checker
   must cover `subject(plan, gap, as_of, result, evidence)`, including the
   exact test, alternatives, mapping, result and evidence references. Only
   after authenticating the review and checking all bindings can the caller
   supply `Review`. Include the review receipt digest and its validity window.
   All digest fields use `sha256:` followed by 64 lowercase hex characters.

A `Review` or `Priority` instance represents a decision verified by the
caller. The types and hashes alone cannot establish trust. Never construct
one from an event, model output or unchecked JSON. The adapter checks the
projection it consumes. Native validation and authorization stay with their
owners.

## Inspect the result

Pass a URT instant as `as_of`. Use integer UTC microseconds since the epoch
for `now`, `issued_at` and `expires_at`. An expiry is exclusive. Read the
clock again before consuming a result. Recompute the view when an input,
observation or policy changes or any review expires.

```python
from urireactor.hypotheses import advice

cases = [(plan, gap, checked_review), (other_plan, other_gap, None)]
view = advice(cases, as_of=observation_time, now=clock())
```

| URG review | Reactor observation |
| --- | --- |
| Confirmed over the entire gap | `SUPPORTED_IN_CONTEXT` |
| Counterexample, even a partial one | `REFUTED` |
| Disputed by conflicting observations | `MIXED` |
| Missing review, untested, access denied or only partial support | `INCONCLUSIVE` |

A missing review remains visible. A stale, contradictory or mismatched
review raises `ReactorError`. Identical repeats count once. Use one decision
context and one source revision per scope. The same gap ID cannot denote
two revisions in a view.

Every test of the same directed relation must support it for that relation
to receive advice. Only `depends_on` contributes to the order, prerequisites
first. An `influences` or `explains` claim never becomes an ordering rule.
A cycle preserves all edges and suppresses both orders. The result always
leaves causality unknown. It neither certifies a regression nor restores a
worker's eligibility.

The provenance fields map to PROV notions. The independent review
`activity` used the pinned gap, test, context and evidence entities. Each
evidence reference names its source. `wasAssociatedWith` identifies the
checker. `wasGeneratedBy` pairs the native result digest with the review
receipt digest. The receipt is the activity identifier in this projection.

## Optional priority

Start with the unranked view. The priority owner must bind its
`subject_digest` to an approved evaluation, verify the external
[priority](https://github.com/wellmanifest/priority) ranking/v2 receipt
and evaluation attestation, and enforce issuer, audience, freshness,
signature and single use. The owner retains the authenticated mapping.
Use the attestation times and the verified ranking digest in `Priority`.
The validity window is at most 900 seconds. Supply the original receipt,
with offset-aware timestamps precise to at most microseconds, to the second
call with the same cases and `as_of`.

The adapter preserves the order of eligible mapped entries. Satisfied,
retired and unrelated items cannot assign a rank. Unmapped supported items
remain unranked. A priority is an input to investigation. It confers no
execution rights and cannot override dependency order, grants or review.
