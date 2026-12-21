# Private dependency export v1

Use the private Core 0.1.0 wheel identified by the #1239 qualification
record. Match the artifact and schema digests separately. The existing
index v1, ReadEvidence and Viewer projection are unchanged. This API
reads native lifecycle streams only. It does not import v0 planning history.

## Caller contract

Use a validated native planning Repository, as for the existing local
Viewer read. The trusted local operator approves a Profile and independent
Pin for this repository, audience and exact planning tip before refresh.
The pin permits disclosure of the source identity. Never accept a digest
or permissions supplied by an untrusted request.

- Pin.repository is repository_digest(repo.identity), SHA-256 over UTF-8
  of Core's local Git directory and ref identity. Pin.commit and Pin.tree
  are full Git IDs. Pin.profile_digest is Profile.digest(), SHA-256 over
  the UTF-8 JSON of the validated profile including defaults, sorted keys,
  ASCII escaping, no whitespace and original permission order.
- Each Permission grants an ID, an approved display title and optionally
  an HTTPS link. Identity, title, containment, direct declarations and
  coverage are mandatory. Set include_state and include_blocking separately.
  Use restricted=True for any subset. Full mode requires all native event
  paths and all referenced IDs. Only grant optional status to external
  endpoints. The epic and expected children must be required.
- Mark incomplete external blocker scans with incomplete=True and unavailable
  reverse hints with hints_unavailable=True. These are reviewed input facts.
  Native lifecycle defaults are authoritative. Core holds on unreadable
  streams and never recovers malformed data by guessing an empty list.

```python
from aitm_core.dependency_export import DependencySnapshot, export_dependencies

snapshot = export_dependencies(repo, approved_pin, approved_profile)
payload = snapshot.wire()
schema = DependencySnapshot.model_json_schema()
```

Consume only the complete returned payload. Check version
`aitm.private-dependencies/v1`, pin and current audience together before
use. Unavailable means discard the replacement. Recheck authorization on
every refresh. A successful read says nothing about subsequent drift.

## Semantics

The UTC cutoff is the committer time of the pinned snapshot. Lifecycle
values come from Core's native event fold at that commit. The time does
not filter individual events. Omitted state or blocking means withheld.
Null means permitted but unknown. Use wire() to preserve this difference.

For each story B, each A in B.blocked_by declares A → B. Never intersect
these declarations with A.blocking. The latter supplies independent
reverse hints only. Parent and children describe containment. Never turn
containment into dependency edges. An unresolved optional external is
represented only by an approved ID. A known declaration remains visible.
An incomplete external list retains known IDs and sets blockers_incomplete.

Incoming coverage is partial for incomplete lists or unresolved blockers.
Any missing external or incomplete blocker scan makes outgoing coverage
partial. A restricted profile reports restricted uniformly. Only complete
coverage permits a verified empty direction. Neither a count nor a
readiness decision is exported. The downstream projection must still
validate the selected epic, children, incident cycles and boundary ancestry
before computing witnesses or counts.

Run the reviewed private build's Python with
`-I -B tools/qualification/dependency_export.py` from this source revision.
The harness injects logical D2 rows at the native fold boundary and checks
the wire round trip against the existing Python projection. The installed
native Git exercise is separate. No Viewer UI, publication or hosting is
part of this contract.
