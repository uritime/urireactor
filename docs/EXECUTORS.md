# Executor measurements

RE-02 has two separate inputs. A local activity report shows where evidence may be
available. A protected verifier can supply reviewed measurements for one
[matching decision](MATCHING.md). Neither input grants permission to run a task.

## Inspect routing history on Linux

Run the following example from an enrolled Reactor checkout. Replace the root,
repository names and first UTC day with the projects in scope. Repeat `--repo`
for each additional primary checkout.

```sh
wellman run --root . -- python examples/coding_agent_runs.py /srv/checkout-root \
  --repo example/alpha --repo example/beta --since 2026-01-01
```

The example visits only `.subactor/sessions/*/artifacts/*` under the named
projects. It calls no executor, model, repository script or network service.
The workspace root must be canonical. Directory traversal uses open directory
descriptors and refuses symlinks. Input files must have a single link, be
regular files and remain stable during the read.

A report covers at most 128 named projects and 1,024 artifact folders. Each
directory listing has a limit of 2,048 entries. The combined listing budget
is 16,384 entries. Narrow the selection when a global limit is reached.
Inspect `skipped` for gaps such as an inaccessible checkout, an ignored
link, an excessive directory listing or an unusable record. An empty
result cannot establish that no work took place.

- The reader accepts up to 64 attempts in each Coding Agent
  `executor-routing.json` v1 record of up to 256 KiB. It checks the configured
  executors, final selection, model consistency and preceding fallback outcomes.
  The routing file's modification time selects the observation window.
- `runs` counts routing attempts by executor and, when available, self-reported
  version. The reader counts a given artifact directory once. Identical session
  and ticket names in different projects represent distinct observations.
  `unavailable` is a structured outcome. The reader ignores diagnostic text.
  Rejection and failure both count as unsuccessful attempts. The original
  outcome counts remain in `routes`.
- A selected attempt remains unchecked. `last_exit` describes only the final
  line found in the last 512 bytes of the associated test log after routing.
  A zero can refer to an intermediate command, an incomplete suite or an
  unrelated operation. No test output, model name or project name is returned.
- For a single attempt, `longest_window_seconds` uses file modification times
  from preflight to routing, rounded up. This interval may include unrelated
  delays. Copies, file changes and clock skew can change it.
- Optional `--reported-cost` reads only closed, trusted OpenCode session
  databases with an unambiguous single OpenCode attempt and a file time between
  preflight and routing. The default skips databases. The optional path needs
  Python SQLite deserialization and limit support plus SQLite 3.37 or newer.
  It queries an in-memory copy of at most 16 MiB and accepts at most 256 rows
  with one numeric dotted version. A sidecar, inconsistent versions or a missing
  feature leaves the version and cost unknown. Cost is a self-report in
  millionths of a US dollar, rounded up. No conversion to a budget is implied.

The CLI always returns an empty `facts` list, `authority=false` and
`execution_allowed=false`. Treat all counts as observations. The CLI has no
path to construct a review or persist a decision.

## Evaluate independently verified measurements

Only the protected caller knows which registry, artifact, revision, review
and input set to trust. That caller verifies the exact target and test
population, completeness of the sample, independence of identities, units,
timestamps, signatures, validity window and evidence contents before using
`urireactor.measure`. Resolve aliases to canonical identities first. Never
deserialize a `Policy` or `Review` from routing history, a workspace or an
incoming event.

Supply a collection of normalized records with the following fields.

| Field | Contract |
|---|---|
| `id` | Stable, nonempty ID unique across all projects, sessions and attempts in the input |
| `executor`, `version`, `type` | Canonical executor URI, version or null, and job type |
| `outcome` | `done`, `failed` or `unavailable` |
| `passed` | Null or an object containing a boolean `value` and a checker URI in `by` |
| `cost`, `seconds` | Null or an object containing a nonnegative integer `value` and an observer URI in `by` |

`summary(records, executor_id, version, kind, target=target_uri)` describes one
group and excludes marks from that executor or endpoint. It can count records
with an unknown version. The descriptive count does not authenticate observers.
Identical copies of a record count once. Conflicting records with the same ID
raise `REACTOR-MEASURE`, even across groups.

For a matching decision, the registry supplies a `Policy` with an exact source
revision, artifact SHA-256, requested capability, independent checker, minimum
sample size and required pass percentage. The target must have an exact numeric
dotted version or a full commit ID. A floating label cannot qualify.

1. Independently calculate `sample_digest(records, need, executor, policy)`.
   This binds the full need including scope, the executor ID, version, target
   URI, policy and the sorted, deduplicated observations in the selected group.
2. The protected verifier authenticates an independent review covering this
   digest. Its `Review` carries the checker, evidence SHA-256, issue and expiry
   times in UTC microseconds and any certified resource limits. A digest only
   identifies the material for verification.
3. Recompute the measurements for **each** decision using fresh authenticated
   inputs. Discard the result after this match. The general matching fact
   format cannot enforce the original scope or target on a copied list.

```python
from urireactor.matching import match
from urireactor.measure import facts

measured = facts(records, need, executor, policy, verified_review, now)
candidate = {**executor, "facts": [*executor["facts"], *measured]}
decision = match(need, [candidate], now)
```

The caller authenticates the existing executor facts separately. In particular,
each permission requires its own current, scope-specific review. A real effect
still requires the Reactor grant. Never reuse measurements with a different
scope, goal, candidate or revision.

An expired, missing or mismatched review contributes no facts. Runs marked
unavailable stay outside the denominator. A failure remains unsuccessful.
A successful outcome still needs a grade from the policy checker. The lower
bound counts known passes. The upper bound adds unchecked attempts. With
at least the required sample size, the capability is true when the lower
bound meets the threshold, false when the upper bound falls short, and
unknown otherwise. No causal inference follows from these counts.

Each resource requires a separately certified bound and measurements from
the same designated checker for every attempted run. A missing observation,
a self-report or an observed value exceeding that bound leaves that cell
unknown. The fact uses the certified bound. The highest value observed so
far cannot guarantee a future limit. A missing permission, open regression
or conflicting fact can still prevent an executor from fitting.

Run `wellman run --root . -- python -m pytest -q tests/test_measure.py`
for synthetic examples. No production verifier, protected registry or
model benchmark is installed by this module.
