# uritime/urireactor

A durable reactor for URI Bus: an event leads through policy, route and plan to one executor and a receipt.

Status: experimental library. There is no service. A trial with URI Bus and Planfile is in [examples](examples/planfile_trial.py).

It does not replace Planfile, URI Bus or an LLM, and it never repeats an effect whose result is unknown. An event is not a permission.

- Scope: `scope://github.com/uritime/urireactor`
- Contract: [docs/SPEC.md](docs/SPEC.md)
- Tasks: [TODO.md](TODO.md)
