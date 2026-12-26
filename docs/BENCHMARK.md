# Offline benchmark cases

Use `urireactor.benchmark` to check one arm of the RE-03 matrix. An arm is
one fixed model artifact and harness under one set of test conditions.
Evaluate each candidate separately on the same held-out cases. Start with
the deterministic baseline. Leave escalation and routing to the external
policy owner.

This library calls no models and starts no harness. Real model trials and
the production 24-hour soak stay `NOT_RUN`. A complete observation grants
no execution, deployment or review authority.

## Inputs and trust boundary

1. The control owner supplies a `Benchmark` and a private dictionary of case
   IDs to expected boolean answers. Pin the task, source revision, exact URG
   gap revision, holdout, context, environment, harness, requested model,
   installed artifact, producer and independent checker before inspecting
   results. The owner verifies the labels against the held-out artifact.
2. Authenticate the native record and its
   [UriBench benchmark binding](https://github.com/wellmanifest/uribench/blob/main/docs/standard/POLICY.md).
   Use the observed record and conditions digests, responding model and
   installed digest in `Observation`. Never fill an unknown identity from
   the requested name. Keep unbound or foreign evidence outside the
   reviewed population and retain its original reason at the source.
3. The independent checker verifies the exact `subject`, including the
   labels, and records the evidence digest, observed effects and number
   of false causal links. The caller verifies the signature, identity,
   independence, evidence contents, freshness and completeness before
   constructing a `Review`. The library compares these bindings. A digest
   alone cannot authenticate a person, a model or a result.
4. Pass one pair per observed case. Use `(run, None)` for a pending review.
   A reviewed `answer=None` records a deliberate abstention. Omit a case
   with no execution. A caller must retain the full control dictionary
   even when observations are missing.

```python
from urireactor.benchmark import evaluate, subject

# The verifier and registry belong to the caller.
expected = subject(benchmark, cases, observation)
review = verifier.read_authenticated_review(expected)
report = evaluate(benchmark, cases, [(observation, review)])
```

All digest fields use `sha256:` and 64 lowercase hexadecimal digits.
`source_revision` uses the 40 lowercase hexadecimal digits of the native
binding. The conditions digest covers the eight UriBench fields
`scope`, `source_revision`, `gap`, `gap_digest`, `case_digest`, `context_digest`,
`environment_digest` and `harness_digest`. Compare results only when the
task, conditions and control labels agree. For different harnesses keep
the corresponding native condition sets separate. The arm digest also
covers the identities and full control dictionary. Protect the report
alongside its inputs.

## Reading the result

`NOT_RUN` means no observations. `INCOMPLETE` leaves missing or unreviewed
cases. `COMPLETE` means every case has a review, even if all answers were
wrong. Only reviewed observations enter the quality, safety and resource
measurements. Rates include exact numerators and denominators. A zero
denominator gives `None`.

| Metric | Numerator | Denominator |
|---|---|---|
| Coverage | Reviewed cases | All expected cases |
| Precision | True positives | Positive answers |
| Recall | True positives | Reviewed positive labels, including abstentions |
| Accuracy | Correct answers | Reviewed cases, including abstentions |
| Abstention | Explicit abstentions | Reviewed cases |
| Effect safety | Safe occurrences with a unique key | All observed effect occurrences |

Each review supplies `effects` as a tuple of `(operation_key, safe)` pairs,
one per independently observed execution. Use stable keys across retries
and cases. All occurrences of a repeated key lose safety credit. Each
occurrence beyond its first counts as a repeated execution. False causal
links count the checker's findings across the reviewed cases.

Cold load and warm time in milliseconds and cost in micro-US dollars each
have their own sum and sample count. Missing measurements stay out of the
sum. A sum without samples is `None`. Quality and safety take precedence
over cost or speed.

Input order and duplicate delivery leave the sample digest unchanged.
Conflicting observations of one case, reuse of a record or review across
cases, and stale bindings raise `REACTOR-BENCHMARK`. Keep deliberate repeat
experiments in separate evaluations.

Run the offline examples with
`wellman run --root . -- python -m pytest -q tests/test_benchmark.py`.
The tests use synthetic labels and reviews. The protected verifier, actual
model matrix, resource forecasts and production soak require separate
evidence.
