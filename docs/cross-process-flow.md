# One sensor delivery across process restarts

Run the following command at the root of a ticket checkout with the dependencies
from the reactor CI job installed in its virtual environment.

```sh
wellman run --root "$PWD" -- python -m unittest discover -s tests -p test_cross_process_flow.py -v
```

Look for both test names ending in `ok` and the component versions printed by
the suite. A skip marked `NOT_RUN` means the component or its version could
not be verified. Treat that result as missing evidence, even when the test
runner exits successfully. The CI job checks its SDK imports before discovery.

## What the two tests observe

1. A URI Bus process publishes one synthetic local sensor into a temporary
   URTLog store. The sensor ID is the Reactor event ID. The reading carries
   the task URI, scope, source and effect ID. The fixture supplies the
   authorized intent and grant separately.
2. A fresh URTLog process queries the sensor as the fixture principal.
   The entire projected row must equal the published row. The next process
   passes that row to the Reactor effect adapter. Only the test target writes
   to the temporary list of effect starts.
3. In the control run, the target replies. The Reactor records success.
   In the interruption run, the process exits after recording a start and
   before returning an acknowledgement. At one simulated second, the lease
   is still live and there is no success receipt.
4. A new process rebuilds a separate SQLite store from the sensor journal.
   The same access-controlled query must reproduce the complete original
   view. Each restart consumes the rebuilt row.
5. After the five-second lease expires, an unconfirmed effect is `unknown`.
   Its evidence gap must name the task and event. Repeating the delivery and
   trying again after its expiry must leave the receipts unchanged. Both
   runs require exactly one effect start.

The test uses the identifiers and durable records covered by PLF-26016 and
PLF-26017. All stores are temporary. No service, live journal, external
target or production grant participates. Production remains on hold.
