# Release PR [#1390](https://github.com/kburson/aitm/pull/1390)

Authenticated GitHub readback and trusted verifier passed 2026-12-21T08:41:18.762177+00:00. The verified candidate combined base 798128af5100890c373c39e6495a03439369ceeb and head 9f240b1069e6dbcd430158c2f72aa12ee4dc246b. Tested commit 7f8a48f2ac95d2be45b5fc34c5bb3074a0a632aa with reviewed tree 406085d6d14d9d1ddb930f83602ae4b56b1da69f. No hosted release qualification.

| Check | Result |
|---|---|
| [Core Python](https://github.com/kburson/aitm/actions/runs/50760174314/job/156644267531) | SUCCESS |
| [aitm-ci](https://github.com/kburson/aitm/actions/runs/50760174237/job/156642459847) | SUCCESS |
| [collect-evidence](https://github.com/kburson/aitm/actions/runs/50760174237/job/156642289224) | SUCCESS |
| [file-checks](https://github.com/kburson/aitm/actions/runs/50760174237/job/156640333462) | SUCCESS |
| [quality](https://github.com/kburson/aitm/actions/runs/50760174237/job/156640333607) | SUCCESS |
| [python](https://github.com/kburson/aitm/actions/runs/50760174237/job/156640333116) | SUCCESS |
| [python-base](https://github.com/kburson/aitm/actions/runs/50760174237/job/156640333407) | SUCCESS |
| [Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/50760174246/job/156639815304) | SUCCESS |
| [Build and archive the HTML coverage report](https://github.com/kburson/aitm/actions/runs/50760174246/job/156639817898) | SKIPPED |
| [Refresh GitHub Pages](https://github.com/kburson/aitm/actions/runs/50760174246/job/156639818649) | SKIPPED |
| [Measure tooling coverage](https://github.com/kburson/aitm/actions/runs/50760174246/job/156638917531) | SUCCESS |
| [Core wheel / Core wheel qualification](https://github.com/kburson/aitm/actions/runs/50760174314/job/156638446460) | SUCCESS |
| [Core tests (unit)](https://github.com/kburson/aitm/actions/runs/50760174314/job/156637508728) | SUCCESS |
| [Core tests (git-1)](https://github.com/kburson/aitm/actions/runs/50760174314/job/156637508604) | SUCCESS |
| [Core tests (git-2)](https://github.com/kburson/aitm/actions/runs/50760174314/job/156637508566) | SUCCESS |
| [Core tests (git-3)](https://github.com/kburson/aitm/actions/runs/50760174314/job/156637508651) | SUCCESS |
| [Core tests (git-4)](https://github.com/kburson/aitm/actions/runs/50760174314/job/156637508536) | SUCCESS |
| [Core Linux containment](https://github.com/kburson/aitm/actions/runs/50760174314/job/156637508443) | SUCCESS |
| [Core wheel / Core installed wheel (linux)](https://github.com/kburson/aitm/actions/runs/50760174314/job/156637449221) | SUCCESS |
| [Publish verified Core release](https://github.com/kburson/aitm/actions/runs/50760174490/job/156637462939) | SKIPPED |
| [github-provider](https://github.com/kburson/aitm/actions/runs/50760174271/job/156637348076) | SUCCESS |
| [Measure core coverage](https://github.com/kburson/aitm/actions/runs/50760174246/job/156638977117) | SUCCESS |
| [Collect full test inventory (linux)](https://github.com/kburson/aitm/actions/runs/50760174246/job/156638919158) | SUCCESS |
| [Core wheel / Core wheel artifact](https://github.com/kburson/aitm/actions/runs/50760174314/job/156637349726) | SUCCESS |
| [Measure usage coverage](https://github.com/kburson/aitm/actions/runs/50760174246/job/156638918135) | SUCCESS |
| [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/50760174358/job/156637348827) | SUCCESS |
| [viewer](https://github.com/kburson/aitm/actions/runs/50760174308/job/156637348358) | SUCCESS |
| [history](https://github.com/kburson/aitm/actions/runs/50760174295/job/156637347841) | SUCCESS |
| [tia](https://github.com/kburson/aitm/actions/runs/50760174228/job/156637348739) | SUCCESS |
| [agent-cost](https://github.com/kburson/aitm/actions/runs/50760174309/job/156637348188) | SUCCESS |
| [Core release candidate](https://github.com/kburson/aitm/actions/runs/50760174490/job/156637349659) | SUCCESS |
| [Core test plan](https://github.com/kburson/aitm/actions/runs/50760174314/job/156637349221) | SUCCESS |
| [Core hosted published-wheel qualification](https://github.com/kburson/aitm/actions/runs/50760174358/job/156637352806) | SKIPPED |
| [Core released wheel (${{ matrix.host }})](https://github.com/kburson/aitm/actions/runs/50760174358/job/156637351458) | SKIPPED |

## Same-head retries

- [Coverage attempt 1](https://github.com/kburson/aitm/actions/runs/50760174246/attempts/1) failed before tooling tests on an HTTP 403 from the Microsoft Ubuntu mirror. Attempt 2 passed. Story integration 591/10,551 (5.60%), all 162 protected files above the floor.
- [CI attempt 1](https://github.com/kburson/aitm/actions/runs/50760174237/attempts/1) failed in the Usage metadata inventory race test, which passed in local isolation and on the hosted retry. [Attempt 2](https://github.com/kburson/aitm/actions/runs/50760174237/attempts/2) failed artifact custody verification following a partial rerun. Full [attempt 3](https://github.com/kburson/aitm/actions/runs/50760174237/attempts/3) passed including collection and trusted verification. No source change or exception.
