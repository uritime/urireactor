# Finding sources and checking read bindings

The [matching](MATCHING.md) library needs facts from independent verifiers.
A repository can help someone investigate a gap even when there is no
verified executor for it. Keep those two decisions separate.

## Find historical sources

Call `discover(raw, expected_sha256, required_tags)` with the original JSON
bytes and a lowercase SHA-256 from a separate trusted inventory. Each item
in the list requires these fields.

| Key | Meaning |
|---|---|
| `repo` | GitHub owner and repository |
| `revision`, `readme_blob` | Full Git commit and README blob IDs |
| `source_url` | Exact GitHub URL for README.md at that commit |
| `tags` | Distinct labels used only for discovery |

Optional description and status strings are ignored. Invalid pins, duplicate
repositories or ambiguous JSON keys invalidate the inventory. The caller
checks actual commit and blob objects independently. This function reads
no checkout, URL or service.

The result contains every matching `Source` in repository order. All requested
tags must match exactly. Empty requests and no matches give an empty tuple.
Keep alternatives visible. Never choose by list position or infer availability
from a single hit.

## Check one independently reviewed link

For an explicitly chosen source, call
`read_binding(source, scope, capability, checker=..., readback=..., registry=..., context=..., catalog=..., clock=...)`.
The caller supplies an authenticated URTLog `AccessContext`, an existing
`UnifiedRegistry`, its local `PolyglotUriCatalog` and a UTC microsecond clock.
This module does not open a live registry, refresh a snapshot or invoke a
handler.

The protected `readback(context, source, scope, capability)` must return all
applicable links. Each `Link` binds the inventory, source pins, exact scope
and capability to an executor ID, operation URI, version, artifact SHA-256
and POA catalog revision. It names the independent checker, evidence SHA-256
and validity interval in UTC microseconds. The caller authenticates the
checker, the evidence and the installed artifact. A digest alone cannot
establish that identity. Never turn untrusted JSON directly into a link.

Only one current link can qualify. Native `decision_candidates` applies
visibility, membership, snapshot freshness and local binding checks. The
adapter asks for pure and read effects, compares the full URI, version and
catalog revision and rejects proposals. It also checks the local binding's
required permissions when a separate role allows viewing the declaration.
An absent, ambiguous, stale or inaccessible result stays `UNKNOWN`.
No diagnostic leaks the hidden binding.

`ADVISORY_READ` expires at the earlier of the review and catalog deadlines.
The result preserves both deadlines and always has `execution_allowed` set
to false. It provides no grant, permission, regression result, measured cost
or time bound. See [measurements](EXECUTORS.md) and [lessons](LESSONS.md)
for the separate evidence needed by matching.
