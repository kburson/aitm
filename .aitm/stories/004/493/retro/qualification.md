# Private Agent Cost qualification

[PR #1175](https://github.com/kburson/aitm/pull/1175) targets d3789a0a23ba729de14f7761ed89bbbd68b1a4e6. Head 7438bb2a980415171b7c480b58bc37991a63d929 and GitHub test merge e9ecc8088b42f3af12cbd2d198f83cb4f5343020 have the same tree 3159a10da57112a2c4bfe90f91a85f45ede1cb5a. [Hosted qualification](https://github.com/kburson/aitm/actions/runs/49446656721/job/152209441806) ran on that merge. The [plan and amendments](../plan/delivery.md) govern the four children.

| Delivery | Initial commit | Final evidence |
| --- | --- | --- |
| #519 | 002bf81e0 | Metadata and host model identity, disabled policy, installation without effects |
| #520 | ed64cf806 | Pinned producer, authenticated selection, replay and aggregation, amended by c785614f1 |
| #521 | 6bc6c0142 | Isolated installation matrix, workflow and receipts, amended by c785614f1 and 7438bb2a9 |
| #230 | 6ca45f739 | Real temporary Git commits through installed C44 and isolated memory storage, plus scope and duration cases |

## Wheel receipts

| Distribution | Package Git tree | Wheel SHA-256 |
| --- | --- | --- |
| aitm-agent-cost 0.1.0 | 6a9128cfc1b73a9559e432538c61f75f5fbbdda7 | 21b14904b614c510f51dabcd083e658288abe9e28ef3b720813b6691b2c84c63 |
| aitm-usage 0.1.0 | 2290822010d7f9153147e460f66f6159b084326b | 16fdeb9a944bc11447f3efb4cb8d9ba2b5640f74533d3cee595c12ba9e8eb1aa |
| aitm-core 0.1.0 | b97697c6e73a8aa9831fe6da56ef0b4eeb8b4203 | 83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df |

Private #72 source ad86ece8ca4d7158a35603cf4da48c64007eaecb. Hashed dependency export SHA-256 0bd9a5299eb0f4f663b1178ed4f2bd79f6e9665bb6204ed47b1090c358c99ebd. Local macOS and hosted Ubuntu matched all three wheels under uv 0.10.6 with Python 3.13.9. Both passed 29 package, 17 producer and 16 receiver cases. A separate local build using trunk Core passed all 29 package cases. The workflow and external call policy checks passed locally.

Core worked without optional packages. Offline installation of the extension without Usage failed as expected. Core plus Usage had no extension declaration. With both wheels, only an enabled host could admit evidence. The new runner registrations are limited to two local read-only Git calls for the source identities.

## Evidence interpretation

The #459 fixture produced 10 cached, 90 new and 20 output tokens. A rate revision changed 381,000,000 to 471,000,000 USD picodollars. Original and revised facts remained separately addressable. A lost reply and retry retained one observation. Changing measured duration from 10 to 50 minutes preserved the original amount. Timing without usage stayed unknown. The installed #51 close history tests qualified Actual without usage. Disputed and partial coverage were exercised separately from complete estimates. No production evidence or billing was created.

The initial source review rejected inclusive overflow and insufficient source and installation proof. Regression tests reproduced overflow and missing roster overlap. The revised package bounds every total and reopens authenticated rosters for multi-story selection. The runner records both source trees, verifies the private Core pin and confirms installed module paths. The coordinator compared hosted and local wheel hashes. Test-only dependencies use the Core export constraints and pinned test tools. This qualification does not authorize publication.

The [trusted verifier](final-verifier.json) passed against the exact test merge. The [second independent source review](reviews.md) passed all four stories. The private Agent Cost job is an explicit additional landing condition for this delivery. Its results are checked separately from the verifier job set. Final cross-peer review and the complete hosted check set precede admission.

## Admission disposition

Independent final XPR passed. Accepted the reviewed tree for merge subject to final base and head readback. The coordinator required and verified the separate Agent Cost job alongside the trusted verifier. All 29 executed checks passed and five publishing or reporting checks were skipped. No branch protection settings changed.

- [python-base](https://github.com/kburson/aitm/actions/runs/49446656729/job/152209572901) · SUCCESS
- [Core test plan](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209676252) · SUCCESS
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49446656709/job/152209442649) · SUCCESS
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49446656721/job/152209441806) · SUCCESS
- [tia](https://github.com/kburson/aitm/actions/runs/49446656724/job/152209441728) · SUCCESS
- [viewer](https://github.com/kburson/aitm/actions/runs/49446656693/job/152209441474) · SUCCESS
- [Measure core coverage](https://github.com/kburson/aitm/actions/runs/49446656700/job/152209442108) · SUCCESS
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49446656705/job/152209441382) · SUCCESS
- [Measure tooling coverage](https://github.com/kburson/aitm/actions/runs/49446656700/job/152209442232) · SUCCESS
- [Measure usage coverage](https://github.com/kburson/aitm/actions/runs/49446656700/job/152209441845) · SUCCESS
- [Publish verified Core release](https://github.com/kburson/aitm/actions/runs/49446656709/job/152209601253) · SKIPPED
- [Core released wheel (${{ matrix.host }})](https://github.com/kburson/aitm/actions/runs/49446656705/job/152209442989) · SKIPPED
- [python](https://github.com/kburson/aitm/actions/runs/49446656729/job/152209572754) · SUCCESS
- [Core wheel artifact](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209676839) · SUCCESS
- [Collect full test inventory (linux)](https://github.com/kburson/aitm/actions/runs/49446656700/job/152209442274) · SUCCESS
- [Collect full test inventory (darwin)](https://github.com/kburson/aitm/actions/runs/49446656700/job/152209442299) · SUCCESS
- [Build and archive the HTML coverage report](https://github.com/kburson/aitm/actions/runs/49446656700/job/152210330694) · SKIPPED
- [Core hosted published-wheel qualification](https://github.com/kburson/aitm/actions/runs/49446656705/job/152209444092) · SKIPPED
- [quality](https://github.com/kburson/aitm/actions/runs/49446656729/job/152209572440) · SUCCESS
- [Core tests (unit)](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209829809) · SUCCESS
- [Core tests (git-1)](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209829786) · SUCCESS
- [Core tests (git-2)](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209829773) · SUCCESS
- [Core tests (git-3)](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209829760) · SUCCESS
- [Core tests (git-4)](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209829828) · SUCCESS
- [file-checks](https://github.com/kburson/aitm/actions/runs/49446656729/job/152209572738) · SUCCESS
- [Core Linux containment](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209829700) · SUCCESS
- [Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49446656700/job/152210327754) · SUCCESS
- [Refresh GitHub Pages](https://github.com/kburson/aitm/actions/runs/49446656700/job/152210331112) · SKIPPED
- [collect-evidence](https://github.com/kburson/aitm/actions/runs/49446656729/job/152210947495) · SUCCESS
- [Core installed wheel (linux)](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209766985) · SUCCESS
- [Core installed wheel (darwin)](https://github.com/kburson/aitm/actions/runs/49446656713/job/152209767012) · SUCCESS
- [aitm-ci](https://github.com/kburson/aitm/actions/runs/49446656729/job/152211103580) · SUCCESS
- [Core Python](https://github.com/kburson/aitm/actions/runs/49446656713/job/152215771135) · SUCCESS
- [Core wheel qualification](https://github.com/kburson/aitm/actions/runs/49446656713/job/152231204693) · SUCCESS

## Landed readback

[Merge c2535c435](https://github.com/kburson/aitm/commit/c2535c4352231870f063b2fed8dfecb7be2b653a) has the reviewed tree 3159a10da57112a2c4bfe90f91a85f45ede1cb5a. The local installation matrix and [hosted post-merge qualification](https://github.com/kburson/aitm/actions/runs/49453320585) each passed 29 package, 17 producer and 16 receiver tests with the same three wheel digests. This includes the #230 replay against installed Core after #521 landed. All five GitHub records are Completed, Delivered and Done with native links to PR #1175. Automated dependency reconciliation cleared the resolved blockers.
