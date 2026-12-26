# Comparing registered heads

Use this optional, read-only view when the monitor lists ticket checkouts and the board needs a refresh. It answers two separate questions.

- Does the primary commit include this registered Git head in its local ancestry?
- Does the local terminal registry refer to that head, a different head or the merge commit for this ticket?

For example, a squash can leave a registered head outside the primary history while the merge commit is present. A branch can also acquire further commits after its PR merges. Neither situation establishes whether the checkout is safe to remove.

## Run locally

Use an unmodified monitor result, an independent canonical SHA-256 from the trusted producer and the workspace containing the primary repositories. The canonical digest is computed by `urireactor.scope_readback.digest` over the decoded snapshot. A hash obtained from the supplied file alone cannot authenticate its origin. On a governed host, run the example through the project's Wellman environment.

```sh
python -m urireactor.registrations --workspace "$WORKSPACE" \
    --snapshot "$SNAPSHOT" --snapshot-sha256 "$EXPECTED_SHA256"
```

The Python entry point is `compare(snapshot, expected_sha256=pin, workspace=workspace)`. Use a trusted clock in integer microseconds. The snapshot must be current both before and after the read. The output expires with the input, and any relevant change invalidates it sooner. Each invocation performs a fresh read. It does not update the monitor stream or the autonomy board.

## Interpret the result

- A binding of `MATCH` requires a single canonical, usable ticket registration on the observed primary with the same repository and head as the pinned snapshot. Aliases require owner confirmation. The reader checks the local metadata links in both directions. Competing registrations are ambiguous, including noncanonical paths and alternate numeric spellings of a ticket. A locked, missing or displaced registration requires another read.
- `head_in_primary` and `merge_in_primary` report only Git graph reachability. An unknown graph or missing object stays `UNKNOWN`. The two fields may disagree.
- `SAME_HEAD` matches the PR head recorded locally. `MERGE_COMMIT` identifies the recorded merge. `AFTER_HEAD` and `BEFORE_HEAD` compare the registration to the PR head. `OTHER_HEAD` requires two successful negative ancestry tests.
- `NOT_OBSERVED` means the local registry supplied no receipt for the ticket. An invalid, unsupported, duplicated or mismatched record yields no PR detail. The reader accepts the plain v1 registry and only a dated, exact GitHub PR merge reference for the target branch. Independently confirm the PR, revisions and review with the protected publisher.
- The counts for ancestry and terminal records cover matched registrations only. Each input ticket appears once per registration. No local paths, branch subjects, actors or credential material are included in the projection.

## Limits

Use a trusted local Linux workspace and a Git version supporting `--no-lazy-fetch` and NUL-delimited worktree listings. Git invocations share a 60-second default budget, capped at five seconds per call. The API accepts a budget of 1–300 whole seconds. An interrupted registration read or exhausted overall budget cannot produce a positive binding. An individual ancestry timeout produces `UNKNOWN` for that comparison. Filesystem stalls and process scheduling can extend wall time. The two observations of each repository detect visible changes without locking it. They cannot rule out a change that was reversed between observations. The monitor records a ticket number and a commit, so a change of branch name retaining both between the original snapshot and this check is indistinguishable.

Only registered revisions, local graph ancestry and local receipts are compared. Uncommitted files, active writers, leases, ownership, remote publication, project status and deployed behavior require their own checks. No registration outcome grants authority to act, clear a lock, take over a lease, retire a checkout or close a task.
