# #1045 delivery checklist

- [x] Accept independent design and plan check. Initial trunk `7edfa1c103daff45a568c8cbceed817df5e5fa8c`. Native admission reports empty hold, infrastructure, and queue.
- [x] Isolate TIA selector policy. Hold stable node identities, run existing API contract witnesses, and record the full-suite ratio using reconciled candidate collection and audit classifications.
- [x] Publish a first-slice PR and verify exact candidate gates and landed tree. Keep #1045 open.
- [x] Verify the pinned 161-file baseline, then cover Core, Usage, and tooling in reviewed slices. Track line, branch and measurement gaps by path. Protect external API witnesses and the suite-level cap.
- [x] Reproduce the final Linux report and verify both applicable metrics are above 90% for every target. Verify the aggregate integration share at or below 8%.
- [x] Capture retrospective, linked PR and Agent Cost evidence. Verify closed issue and Done board status.

## First slice candidate

[PR #1046](https://github.com/kburson/aitm/pull/1046) moves 38 TIA selection cases to injected snapshots and preserves their node IDs and assertions. The tested candidate is `52dbac3878f1689b761990af9a46a2ebdef2a03f`. The local audit denied file, subprocess and socket effects in all 38 converted test calls. All 53 selection cases and the 120 targeted TIA and coverage cases passed. The 3,546 Darwin collection IDs match the catalog. [Inventory reconciliation](../attachments/tia-isolation-inventory.json) yields 430 / 5,602, or 7.68%. Preliminary independent source and catalog review passed. Hosted candidate verification and merge are pending. Coverage work is evaluating the same pinned 161-file baseline in separate component worktrees.

Exact hosted source and gate-control disposition **Pass**. Independent readback matched head, base, synthetic merge parents, tree and both hosted runs. Repository trusted verifier passed on the same tree. [Canonical CI](https://github.com/kburson/aitm/actions/runs/47670096449/attempts/1) · [Core CI](https://github.com/kburson/aitm/actions/runs/47670096451/attempts/1) · [Verifier receipt](../attachments/tia-trusted-ci.json)

Landed [PR #1046](https://github.com/kburson/aitm/pull/1046) at `d80e1b100545f59b7a8b3abbdf1958483f6d9ad0`. The authenticated merge and ancestry agree with the reviewed tree `ad4403fdd68f9c366b1d91d2b07639fd0f2e25b9`. Pre-merge native admission passed. The project remains Dev for the coverage slices.

## Coverage reporting slice

[PR #1047](https://github.com/kburson/aitm/pull/1047) measures the complete CI, board-sync, dashboard and Core tooling suites. Independent source and gate review passed at `60e7f3fded29e9559e3673bf3e03766defa383a6`. The trusted verifier authenticated tested merge `571d00960e592a53e7f280597681ed1d38750f84` and tree `79365df15d18a1d31b4f64ef43a8256e349170e5`. Native admission passed. Coverage-publishing verification requires the post-merge trunk run. [Canonical CI](https://github.com/kburson/aitm/actions/runs/47671554296/attempts/1) · [Core CI](https://github.com/kburson/aitm/actions/runs/47671554229/attempts/1) · [Verifier receipt](../attachments/reporting-trusted-ci.json)

Landed PR #1047 as `ec11bc68f031dbd4e0f3d09f557ba84eef30a6be`. Remote ancestry and tree match the authenticated candidate. [Trunk CI](https://github.com/kburson/aitm/actions/runs/47672132967)

The first expanded publication exposed two runner prerequisites. Two historical TIA boundary tests needed Git objects outside a shallow checkout, and the offline attestation boundary test needed GitHub CLI 2.97.0. [Failed publication](https://github.com/kburson/aitm/actions/runs/47672451181/attempts/1). [PR #1048](https://github.com/kburson/aitm/pull/1048) gives the tooling lane complete Git history and the existing checksum-pinned CLI. All three cases passed in a Linux reproduction with the correct dependencies. The exact download site has a matching external-call policy entry. The trusted verifier and native admission passed. [Canonical CI](https://github.com/kburson/aitm/actions/runs/47672897429/attempts/1) · [Verifier receipt](../attachments/reporting-runner-trusted-ci.json)

The tooling coverage candidate adds 421 isolated cases. The complete local tooling run passed 1,641 tests and 147 subtests, plus 51 Core developer-tooling tests and five platform skips in a separate shard. The combined report exceeds both thresholds on all 39 pinned tooling targets. The newly measured TIA probe also exceeds both thresholds. The exact Linux publication is pending.

An independent review of PR #1048 passed at head `fd0212c193fbe780e2736db9326f887832dce25b` and tree `4adc0d93375d2ed25abada95ce40690236db833f`. The reviewer checked the checksum, workflow permissions, exact external-call guard entry, and authenticated canonical and Core run readback. The registered review CLI was unavailable, so the review was independently performed off-platform. [Core CI](https://github.com/kburson/aitm/actions/runs/47672897347/attempts/1)

PR #1048 landed as `287a58ffd17428d9b5cfd47f2c7bb4aeacea96cc` with the verified tree. [First corrected Linux publication](https://github.com/kburson/aitm/actions/runs/47673884780/attempts/1).

## Tooling unit coverage slice

[PR #1049](https://github.com/kburson/aitm/pull/1049) earned an independent off-platform pass at exact head `5eea066b2ba615f2e22b810beee80ed7219fe1a6` and tree `b01c51021ee93b5364aa6aa51cfbf6b367f74e2d`. The reviewer reconciled all 421 new node IDs and ran them with an audit hook rejecting process and socket effects. Authenticated canonical and Core CI, the trusted verifier, and native delivery admission passed. [Canonical CI](https://github.com/kburson/aitm/actions/runs/47673566734/attempts/1) · [Core CI](https://github.com/kburson/aitm/actions/runs/47673566659/attempts/1) · [Verifier receipt](../attachments/tooling-trusted-ci.json)

PR #1049 landed as `5012a065a42f07f843e18c07489a741584563a62` with the authenticated tree. [Trunk CI](https://github.com/kburson/aitm/actions/runs/47674090997)

The first corrected expanded Linux report published successfully. It measured all five prior TIA gaps and added one target, bringing the per-file acceptance inventory to 162. [Measurement scope and qualified baseline](../attachments/measurement-scope.md)

## Usage unit coverage slice

[PR #1050](https://github.com/kburson/aitm/pull/1050) adds 744 isolated cases. Independent review passed at head `f17cb4b4009e8322c35cfeb475955f449bf48dfd` and tree `896b45cc53675d8c8dd6f8e80573d5f615128ded`. The reviewer reconciled all 744 node IDs and reran 174 cases in three representative suites. The combined local run of changed test files passed 1,079 tests with one platform skip. The local branch measurements overlaid with the pinned Linux baseline clear the strict threshold on all 35 Usage paths. Canonical, Core, and portability checks passed at the authenticated head. Trusted verification and native admission passed. [Canonical CI](https://github.com/kburson/aitm/actions/runs/47674185574/attempts/1) · [Verifier receipt](../attachments/usage-trusted-ci.json)

The 40 tooling targets cleared both applicable thresholds in the published Linux artifact at `5012a065a42f07f843e18c07489a741584563a62`. [Tooling publication](https://github.com/kburson/aitm/actions/runs/47674406174/attempts/1)

PR #1050 landed as `062a613255887ae57a029d28e51533d7c5bea51c` with the authenticated tree. An independent execution audit passed all 744 added cases with process/network effects blocked. The audit allowed the standard asyncio loop's internal wakeup socket pair. [Usage trunk CI](https://github.com/kburson/aitm/actions/runs/47674690515/attempts/1) · [Usage coverage publication](https://github.com/kburson/aitm/actions/runs/47675138645/attempts/1)

## Core unit coverage slice

[PR #1051](https://github.com/kburson/aitm/pull/1051) contains only Core unit-test edits. The exact candidate `7efff2f3c9567cb52bae8a6039ba6ccaf80197ac` passed 2,965 local unit cases and independently clears both applicable metrics on all 87 pinned Core targets. Linux validation and exact candidate review are in progress.

The Usage Linux report verified all 35 targets and retained the 40 tooling passes. The complete Core candidate suite passed 2,965 cases on Darwin and Linux. The cross-platform inventory reconciled to 430 integration cases among 7,843 (5.48%). [Usage coverage publication](https://github.com/kburson/aitm/actions/runs/47675138645/attempts/1) · [Candidate suite inventory](../attachments/suite-candidate-inventory.json)

The independent reviewer passed the exact Core candidate. The registered review CLI was unavailable, so the review was performed off-platform. The reviewer authenticated the hosted test-plan archive and Core unit receipt and confirmed the published candidate evidence matches exact synthetic merge `ba0894e592ae650f2ebfa1ff7824855818a6cc15` with reviewed tree `8881396cd4c0027a340ac7e7ccaf9f4d176e3e37`. All hosted Core and canonical CI jobs passed. The repository's trusted verifier and native admission passed. [Canonical CI](https://github.com/kburson/aitm/actions/runs/47675094571/attempts/1) · [Core CI](https://github.com/kburson/aitm/actions/runs/47675094570/attempts/1) · [Verifier receipt](../attachments/core-trusted-ci.json)

PR #1051 landed as `8dfaae66b90775b3166184cdbbfc5a12c199f01d`. Remote ancestry and the merged tree match the exact reviewed candidate. [Trunk CI](https://github.com/kburson/aitm/actions/runs/47675597647/attempts/1)

Rebuilt the original 307-file Linux report with the exact original source and archived Core, Usage, CI-helper and board/dashboard inputs. All counters, missing lines and branch arcs, and scope records matched the original. The rebuild generated a new timestamp. [Baseline reproduction receipt](../attachments/baseline-reproduction.json)

The exact landed Linux publication passed. All 162 files met the strict floor, and no affected file changed its coverage denominator. An independent rebuild at the landed commit reproduced all report data except the generated timestamp. The final suite inventory confirms 430 integration cases in 7,843 total. [Landed report](https://github.com/kburson/aitm/actions/runs/47675928663/attempts/1) · [Landed reproduction receipt](../attachments/landed-reproduction.json) · [Closeout](../retro/delivery.md)
