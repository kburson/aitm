Formal direct XPR for kburson/aitm #1446, plan only, round 2. Independent reviewer Grok 4.7 High. Codex author and responder. Evaluate the complete target SHA-256 dabbee887699f247c1b742f9d48ceab75072e6b47085a4cb9e7cfc9b4f834a82 supplied below. No tools or delegation. Identify material correctness, scope or evidence issues. Decide independently. Return Markdown under 500 words with explicit ACCEPT or REVISE naming kind and digest, open finding IDs with actionable reasons or explicitly none. Accept only if all material findings resolved. Do not require actual implementation at document stage.
TARGET START
# #1446 · Implementation plan

Design SHA-256 cc71acc382b8b950c8c1a290e8adf78fd45adebfb3cf135a3027fd753d6c76b0. Base d948ddf54473c4339650adbe1e22c1791306191a. Standalone target trunk. Codex implements and owns closure. Four active agent-hours maximum including review. Record waits and actual effort separately.

1. Record separate direct Grok 4.7 High XPR acceptances on this plan and the exact design using the user-selected roles in direct-review.md. No old tool. Recheck owner, scope, dependencies, base, delivery admission and JIT. Stop on scope drift or missing required proof. Work in a dedicated branch and worktree only after gates pass.
2. Start isolated red tests in tools/ci/tests/test_adoption_launcher.py. Inject fake observers and read callables or temporary miniature wheels with independent test pins. Test refusal before dispatch on wrong interpreter and launcher, changed, missing, extra and linked payloads, wrong import origins and missing, variadic-only or incompatible ports. Cover a valid read, repeat, nonzero and invalid read results. Verify call counts, deterministic receipt and absence of success on failure. No new integration suite.
3. Add tools/qualification/adoption_launcher.py outside the installed package. Keep verification separate from the effect boundary. Use strict absolute canonical inputs, trusted launcher-body and interpreter pins, exact shebang, stable wheel names and full package comparison. Reject shadow candidates before import. Run the verified bin/python under -I -S -B -X pycache_prefix=/dev/null. The -X argument sets the prefix in-process before imports. Verify sys.pycache_prefix equals /dev/null and all isolation flags before inspecting or importing packages. No reliance on environment variables or -B alone. Reject if bypass is inactive. Only then ignore ordinary __pycache__ subdirectories. Reject linked payloads and unrelated files including adjacent sourceless .pyc files. Keep the explicit venv executable path even when its binary is a symlink. Reverify in the child. Use only standard library until both packages pass. Append just the selected site to isolated stdlib paths. Check import origins, the three explicit keyword ports and callable binding. The approved callable and read run in that process. Once only, call the verified main with no injections using argv "aitm --json migrate v0 --dry-run --tip 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 --planning-branch planning --default-branch trunk". No writes, credentials, external sends or forwarded arguments. Capture exact UTF-8 stdout including final LF and require exit zero and SHA-256 b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb. This is the [prior installed result](https://github.com/kburson/aitm/blob/f7258866d3c8f82da3ba2a9c56401936708d6859/.aitm/stories/014/1445/plan/evidence/replay.txt#L3-L6) for that input and Core wheel 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14 from #1445 head 17bd2d0e3dc841df8a728096de2474978027ab92, tree identical to d948ddf54. Report bounded failure reasons and deterministic receipts. No user command passthrough or mutable approval cache.
4. Document the trusted invocation, offline environment, immutable receipt capture and limits in docs/learn/private-build.md. Keep existing rehearsal and hosted checks unchanged. Follow existing test catalog and external-call checks for any required classifications of these specific additions. No gate relaxation. Run focused and adjacent tests, formatting and applicable CI.
5. Under macOS network denial use separate private installations and independently compare the retained wheels against source. First test the real stale same-version build with approved reference wheels. Confirm failure before any read or write. Then run the approved build twice from the pinned repo with a clean environment and compare separate stdout receipts. Preserve the first one. Change only a disposable copy's installed payload and require refusal before dispatch. Also prove an interpreter or launcher mismatch. Record exact build, input pins, outcome, digest, durations, no sends and no launcher switch. If proof fails preserve the boundary. Do not modify the user's installation, PATH, history, issue identities, migration or hosted state.
6. Open a dedicated PR referencing #1446. Record exact base, head and tree, authenticated CI, trusted verification, SAR and separate independent Grok 4.7 High PR XPR. Retain every request, response, disposition, pin and result under #1446 on planning. Revalidate changed heads. Each review has its own 20 rounds. Repeat admission, merge after clearance, verify the delivered tree, sign off with cost evidence, complete housekeeping and reconcile linked PR, issue and Project. Never infer #1402 acceptance.
TARGET END
Design reference
# #1446 · Verify the isolated adoption launcher

At the same Core 0.1.0 label, the installed PATH command at 0edce47af26f lacks all three injection ports. A version check would pass. Qualify the explicit private macOS installation for this adoption rehearsal only. The check must run outside the possibly stale package, before using it. No PATH lookup for aitm, global installation, provider connection, authorization, general release selector or adapter decision.

## Reviewed inputs

Trusted tool from the reviewed checkout, absolute private venv root and wheel directory supplied by the operator. Bind these fixed SHA-256 pins independently of the installation. No reading expected hashes from the target's RECORD or generating them from the candidate on first use.

| Input | SHA-256 |
|---|---|
| CPython 3.13.9 macOS arm64 executable | b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a |
| uv console script after its exact absolute bin/python shebang and LF | f430f746ca3a57eb562d7f2f73e23a18311894235505e17174d7d221b84bc7b4 |
| aitm_core-0.1.0-py3-none-any.whl | 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14 |
| aitm_github-0.2.0-py3-none-any.whl | a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa |

Selected source d948ddf54473c4339650adbe1e22c1791306191a includes the landed #1445 mapper. The retained Core wheel matches that tree. GitHub payload is unchanged from 4637c7bc4. Prove both against source on replay. Treat the OS, trusted bootstrap, standard library, locked third-party dependencies and private, quiescent directories as trusted. No claim against hostile concurrent replacement. Never take a path or receipt as permission for later work.

## Selection boundary

A trusted standard-library qualification script verifies the explicit bin/python bytes before dispatch, and verifies bin/aitm is the expected regular launcher for this venv. Use an isolated interpreter with site startup and bytecode writes disabled. Recheck in the selected process and confirm its actual executable, version and flags. Avoid ambient imports, startup hooks and cached bytecode. Compare every installed file under aitm_core and aitm_github to the independently pinned wheel members before importing either. Reject unexpected payloads, symlinks, escapes, missing files, unreadable data and changed bytes. Exclude ordinary __pycache__ only when those caches cannot load. Validate import origins for both roots, the CLI module and loaded package modules against the exact site and verified files. Fail closed on shadowing. Require main to explicitly accept draft_issuer, plan_entry_issuer and projection_reader as keyword parameters with None defaults and allow no-argument binding. Variadic kwargs alone never suffice.

Invoke only that verified callable in that same process with fixed argv for one disconnected read, the JSON migrate v0 dry run on planning 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 with planning and trunk refs. No forwarded commands, injections or credentials. Confirm completion and pinned report identity. Run under external network denial in a clean environment. No writes by the selector or native changes. A mismatch exits nonzero with the failing boundary and expected build, without running the read or publishing success. Recheck each invocation.

## Receipt and independence

Return deterministic JSON on stdout after successful verification and read. Bind build, selected location by digest, actual interpreter and launcher digests, package pins, validated imports and interfaces, input and result digest. No secrets or absolute machine paths in public evidence. The caller saves the first receipt without overwrite and compares a fresh second invocation against it. Failure leaves the retained receipt intact. This proves repeatable selection and a disconnected read only. Any later effect needs a fresh check and separate authority.
Story at intake
---
schema: "aitm.story/v0"
id: 1446
title: "[Defect] Detect a mismatched installed launcher before starting native work"
kind: "defect"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1446"
parent: null
rank: 110
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:49Z"
updated: "2026-12-25T03:32:57Z"
last-branch: "planning"
estimate: {"agent-hours": 2, "size": "S"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Defect] Detect a mismatched installed launcher before starting native work

Blocks #1402 · P0 · Rank 110 · S · Estimate 2 agent-hours

## Failure

The PATH build `0edce47af26f` and reviewed Core report the same version. Only the reviewed entry point accepts the draft issuer, plan-entry issuer and projection reader. A version check alone can select an unusable runtime.

## Smallest deliverable

For this adoption run, resolve the explicitly pinned isolated installation and verify its interpreter, package bytes, imports and required interfaces before any command with effects. Report the selected build and any mismatch. Verify the draft issuer, plan-entry issuer and projection reader parameters explicitly.

## Independent acceptance

Exercise two same-version builds. The stale build stops before any write. The approved build runs one disconnected read through the selected entry point. A changed payload fails. Preserve the selection receipt across a second invocation. Assert zero external sends.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop before changing PATH or installing globally. Leave general release selection to #1260 and #1264. Selection alone grants no hosted authority. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [ ] Grok XPR accepted the exact story design.
- [ ] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Backlog publication only. No live execution or cutover authority.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
Owner authorized execution using direct formal review as follows
# Direct review sessions · adopted 25 December 2026

Owner decision for #1446. Direct formal sessions replace the old tool requirement. This supersedes the broker recovery prerequisite in the earlier review notes for this work. No registration, installation of the legacy tool, activation, hook or broker receipt is required. Keep all independent delivery gates and prior records.

A user selects a type, installed harness, model and effort for each role, including a responding collaborator when needed, and directs AITM to connect. The procedure is independent of harness or provider. Adapter choices are deferred. No automatic connection is claimed in this manual pilot. The named reviewer in this story is a user selection. Preserve all nonsecret session collateral here on planning. Use session aliases instead of raw runtime identifiers. Keep provider transport metadata private. No confidential review content may be omitted silently.
## Session selection

Before requesting review, show the effective choices and their source. Reuse explicit owner selections. Ask only for missing choices that affect the outcome. Record type, owning story, subject, purpose, exact revision, requested provider, model and effort per participant, and who owns each role. Allow a user to reverse the roles before launch. A coordinator may assemble evidence but cannot issue a reviewer's verdict. If an existing author session cannot change models, select an appropriately configured collaborator or stop. Never silently substitute a model or effort. Record reported settings separately from requested settings and flag any gap.

| Type | Participants |
|---|---|
| SAR | One selected worker from the author's provider family performs self-assessment. No independent approval credit. |
| SPR | Author or responding collaborator and reviewer in distinct sessions of the same provider family. |
| XPR | Author or responding collaborator and reviewer in distinct sessions and provider families. Check independence against the actual author and all implementers, even when another agent handles responses. |

In a pair, designate the reviewer who inspects and decides and the responder who evaluates findings, edits within scope and returns evidence. Track additional advisers separately. If a reviewer becomes an implementer, obtain fresh independent review. A supplemental session cannot replace a mandated level or named reviewer. For #1446 use Grok 4.7 High as reviewer in separate design, plan and PR-head XPR sessions. The two document verdicts precede implementation.

## Planning record

Use .aitm/stories/<bucket>/<owner-id>/<kind>/reviews/<session-key>/ on planning. Use design or plan for documents and source for code. Include the owner ID, kind, level, UTC start and a unique suffix in the key. For example, the #1446 design path begins .aitm/stories/014/1446/design/reviews/1446-design-xpr-. Record the owning story in every manifest, even if the artifact lives elsewhere. Link each session from the story checklist and review index. Keep an explicit predecessor reference on a replacement.

- Save the selection, roles, session aliases, scope, acceptance criteria, instructions, exact request and input packet with attachments, original path, base commit, content digests and timestamps. For code capture repository, PR, base, head, tree, reviewed diff and verification evidence.
- Keep every round's original publishable reviewer response, finding IDs, author response, disposition, changed bytes or reproducible patch, new digest, reviewer decision, model and effort observations, timing and costs. Mark unavailable values unknown. Record failed launches, interruptions, recovery, rejected and superseded attempts.
- Keep document import files together using the existing portable manifest, numbered patches starting at 000 and paired reviewer and author responses starting at 1. Use the source-review schema for code. Keep supplementary collateral beside the import bundle. Verify replay and identity mapping before claiming Core validation. Manual evidence carries declared-manual assurance only.
- Checkpoint each round on planning. Verify the committed inventory and hashes by readback. Keep prior rounds intact. Link the final evidence commit from the checklist. Never count a local scratch folder as durable delivery.

## Public repository handling

Prepare publishable inputs before dispatch. Never commit credentials, authentication material, raw provider session identifiers or private transcripts in plaintext. Use stable aliases and preserve required confidential originals in an encrypted attachment in the session folder only with approved recipients and verified recovery. Never store keys there. If safe retention is unavailable, keep originals private and mark publication incomplete. Do not claim a redacted copy is the original.

## Decision and recovery

Only the designated reviewer can explicitly accept the exact final revision after all findings are accounted for and closed. Keep the decision and its original evidence together. Require independent checks for stale revisions, role conflicts and missing rounds. Preserve applicable CI, SAR, verification and merge requirements. A change invalidates acceptance for that artifact. Each review has 20 rounds, one initial attempt and at most one recovery. After interruption verify the last completed exchange before sending again. An unknown outcome stays unresolved. An accepted review closes. A newly opened review has its own allowance.

Supersede the legacy tool requirement for covered sessions. No peer-review installation, registration, activation, broker, hooks, native receipt or invocation is required. Preserve prior evidence and existing registrations. Do not convert prior advisory conversations into formal credit. Validate the first direct session against the actual evidence rules before claiming the process works end to end.
Pinned baseline and measurements
2026-12-25 UTC. Network and file writes denied for read-only signature inspection on macOS, isolated Python -IB. No operator commands or external sends. Both have the same interpreter binary digest.
PATH resolves 0edce47af26f6db957664cc97a36cd3062af9ca2. Core 0.1.0 main() -> int. Missing draft_issuer, plan_entry_issuer and projection_reader.
Selected Core d948ddf54473c4339650adbe1e22c1791306191a tree a52f7f12bcb637fe1922be7481c127f505f31912. Core 0.1.0 main(*, draft_issuer=None, projection_reader=None, plan_entry_issuer=None) -> int. GitHub package unchanged since build 4637c7bc4. Expected pins in design.
Relevant implementation at d948ddf54473c4339650adbe1e22c1791306191a
"""Run with Python 3.13 from a clean checkout. No live launcher writes."""

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PACKAGES = ("core", "github", "usage", "agent-cost", "tia", "viewer")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(wheels, expected, site, python, probe):
    actual = {p.name: digest(p) for p in wheels.glob("*.whl")}
    if not expected or actual != expected:
        raise ValueError("wheel inventory mismatch")
    if probe["python"] != python or probe["provider"] != "0.2.0":
        raise ValueError("incompatible interpreter or provider")
    if not probe["modules"] or any(
        not Path(p).resolve().is_relative_to(site.resolve())
        for p in probe["modules"].values()
    ):
        raise ValueError("non-installed import")


def _verify_build(build: Build, repo: ReadRepository) -> None:
    raw = build.manifest.read_bytes()
    _require(
        hashlib.sha256(raw).hexdigest() == build.manifest_digest, "manifest changed"
    )
    manifest = json.loads(raw)
    python = Path(sys.executable)
    root = build.manifest.parent
    _require(
        manifest["executable"] == str(python)
        and digest(python) == build.python_digest
        and digest(root / "venv/bin/aitm") == build.launcher_digest,
        "wrong runtime",
    )
    _require(
        repo.is_commit(manifest["revision"])
        and repo.commit_tree_oid(manifest["revision"]) == manifest["tree"],
        "build source",
    )
    wheels = {p.name: digest(p) for p in (root / "wheels").glob("*.whl")}
    _require(wheels == manifest["wheels"], "wheel inventory")
    site = Path(manifest["site"])
    modules = installed_modules()
    # A matching version or an installation's own RECORD is insufficient.
    for name in ("aitm_core", "aitm_github"):
        origin = str(site / name / "__init__.py")
        _require(
            modules.get(name) == manifest["modules"][name] == origin, "wrong import"
        )
        matches = [w for w in wheels if w.startswith(name + "-")]
        _require(len(matches) == 1, "package wheel")
        with ZipFile(root / "wheels" / matches[0]) as archive:
            expected = {
                p
                for p in archive.namelist()
                if p.startswith(name + "/") and p.endswith(".py")
            }
            installed = {
                p.relative_to(site).as_posix() for p in (site / name).rglob("*.py")
            }
            _require(
                bool(expected)
                and installed == expected
                and all(
                    (site / path).read_bytes() == archive.read(path)
                    for path in expected
                ),
                "package contents",
            )

        app.command(prefix, help=help_text, context_settings=settings)(
            route_callback(prefix)
        )
    return app


def main(
    *,
    draft_issuer: "ScopedIssuer | None" = None,
    projection_reader: "ProjectionReader | None" = None,
    plan_entry_issuer: "ScopedIssuer | None" = None,
) -> int:
    """Supply one issuer. Entry recovery also accepts a read-only Project reader."""
    try:
        reads = read_routes(sys.argv[1:])
        if draft_issuer is not None or plan_entry_issuer is not None:
            cli = build_cli(
                reads or ROUTES,
                draft_issuer=draft_issuer,
                projection_reader=projection_reader,
                plan_entry_issuer=plan_entry_issuer,
            )
        else:
            cli = build_cli(reads) if reads else build_cli()
        cli()
    except SystemExit as error:
        if isinstance(error.code, int):
            return error.code
        raise
    return 0
Codex disposition. F1 accepted. Bind the exact command, planning tip and stdout bytes to the prior receipt and wheel. F2 accepted as a specificity gap. We did not intend to rely on an environment variable. A network-denied CPython 3.13.9 probe with -IB -S -X pycache_prefix=/dev/null returned sys.pycache_prefix /dev/null and /dev/null/example/aitm_core/cli/app.cpython-313.pyc for the example source. Require that in-process state before ignoring any ordinary cache and reject symbolic links.
