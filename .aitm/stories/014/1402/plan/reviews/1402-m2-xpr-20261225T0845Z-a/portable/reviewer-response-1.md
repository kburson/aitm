---
story: 1402
level: "xpr"
artifact_path: ".aitm/stories/014/1402/plan/rerun/m2/packet.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1402-m2-xpr-20261225T0845Z-a"
artifact_digest: "sha256:0057439c8e5eaf2c72c5c3f7fbdf9a7b300377c16937344ee60e1ba06bc4c90c"
finding_ids: []
---
## Decision

accepted

## Original response

ACCEPT
kind: m2 evidence
digest: 0057439c8e5eaf2c72c5c3f7fbdf9a7b300377c16937344ee60e1ba06bc4c90c
Open findings: none

The packet justifies milestone 2 on two fresh disconnected trials of build `de361838e013d515e5b03465ed770abb936ccf3c`.

M1 reruns match the required gate. Both reject the stale launcher with empty stdout, pin the two wheel digests, repeat historical 824/9801/9798 and planning 829/9849/9846 scans, keep 3 opaque records and 52 reservations, record cutover blockers 0 with the injected `unsupported-required-legacy-event`, and leave refs unchanged. `comparison.txt` records census equality for both trials.

Each M2 store shows one durable claim, one POST, and issue 1 committed before timeout (code 5, pending). Hidden and duplicate are separate processes with distinct pids and the same claim, policy, and records tip, and they keep publication pending. Recovery then returns code 0, verified publication, issue 1, one list read and one detail read, and the single `project-backlog` action. The request count stays 1. The tip chain is continuous: send advances, both holds stay put, recover advances, and every reader remains on that tip.

Capture binds that publication, operation, repository, and issue. The synthesized board and receipt match it, including Owner revision and request digest. Viewer 8 and writer 7 differ. All seven negatives (substituted item, stale Owner, missing, incomplete, writer signature, self viewer, wrong digest) keep that exact action. Current issuer-signed evidence alone clears it. The next process, with stale Owner, restores pending. Reader queries sum to 6, writes stay 0, and evidence hashes stay fixed. The trials use different keys, policies, operations, and Git ids and agree in effects.

Scope stays inside the disconnected parent proof. Real permissions, authenticated host transport, and concurrent writers remain outside this packet. The clear is a read-time determination. Writer time is injected at 1799999999, reader expiry is 1800000000, and the recorded run timestamps fall before that expiry.