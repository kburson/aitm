---
{
  "blocked-by": [
    377
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/reviews/2026-11-18-374-source-review.md",
    "plan/trusted-pr-381.json",
    "retro/2026-11-18-374-delivery.md"
  ],
  "id": 374,
  "issue": "https://github.com/kburson/aitm/issues/374",
  "kind": "story",
  "origin": ".aitm/stories/003/370/plan/2026-11-18-370-linux-suite-then-tia-probe.md",
  "parent": 372,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Supervise the service without launchctl",
  "trips": []
}
---

# Supervise the service without launchctl

[Issue](https://github.com/kburson/aitm/issues/374)

[GitHub issue #374](https://github.com/kburson/aitm/issues/374) · [Parent #372](../372/story.md) · [Plan](../370/plan/2026-11-18-370-linux-suite-then-tia-probe.md)

Project 24 Rank 510. Priority P2. Size S. Estimate 3 agent-hours.

#377 has moved the required Python jobs to Linux and removed the tests that require a Mac. This pull request runs on that suite.

`ServiceSupervisor` is the AITM service. `cli.py` and `qualification.py` use it. Start writes a pid file and a heartbeat, mode `0600`, and runs the service loop in a child process. Stop signals that child and waits until the pid file is gone. Status is the heartbeat age and the pid. The supervisor does not launch Grok. It does not call `/bin/launchctl` and it does not load `/usr/lib/libproc.dylib`.

A scope hook from a Grok session the person started is still accepted. `sources/grok_scope_hook.py` walks the parent chain of its own process, at most 8 hops, and matches the qualified Grok pid, start time, and executable. The supervisor's pid file is the service record. It is not that Grok process.

On Linux the walk reads the parent, start time, and executable from `/proc/<pid>`. On Darwin the walk reads them with `proc_pidinfo` and `proc_pidpath`. A hop that cannot be read rejects the hook. The Linux walk does not load `libproc`. The required suite runs the Linux walk.

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

