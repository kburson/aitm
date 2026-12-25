Resume the same formal Grok 4.7 High XPR #1446 on PR #1451, same reviewer and author. This is the sole recovery from context truncation. No tools of any kind. No external access. Use this self-contained complete packet only. All 508 added lines in five files follow at zero unchanged context (no removed lines). No implementation edits since the previous request. Evaluate implementation, full code, tests, scope, and the eight catalog entries plus five exact CI policy fingerprints. Independent verdict under 400 words naming exact head bafdbc6ba8ed47f92ef1a46f72b8104d84091716 and tree 63ffc30ad6da7a2a755ce7c7ac3978b68683c93e. State ACCEPT or REVISE and any open findings with IDs. Explicitly state if CI control changes accepted. No acceptance if incomplete. Acknowledge end marker. Trusted gate verifier requires reviewed tree after this verdict.
{"parents":["d948ddf54473c4339650adbe1e22c1791306191a","bafdbc6ba8ed47f92ef1a46f72b8104d84091716"],"sha":"a93bda27818709bad90ad76549991c340d9bb234","tree":"63ffc30ad6da7a2a755ce7c7ac3978b68683c93e"}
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
# #1446 · Implementation plan

Design SHA-256 cc71acc382b8b950c8c1a290e8adf78fd45adebfb3cf135a3027fd753d6c76b0. Base d948ddf54473c4339650adbe1e22c1791306191a. Standalone target trunk. Codex implements and owns closure. Four active agent-hours maximum including review. Record waits and actual effort separately.

1. Record separate direct Grok 4.7 High XPR acceptances on this plan and the exact design using the user-selected roles in direct-review.md. No old tool. Recheck owner, scope, dependencies, base, delivery admission and JIT. Stop on scope drift or missing required proof. Work in a dedicated branch and worktree only after gates pass.
2. Start isolated red tests in tools/ci/tests/test_adoption_launcher.py. Inject fake observers and read callables or temporary miniature wheels with independent test pins. Test refusal before dispatch on wrong interpreter and launcher, changed, missing, extra and linked payloads, wrong import origins and missing, variadic-only or incompatible ports. Cover a valid read, repeat, nonzero and invalid read results. Verify call counts, deterministic receipt and absence of success on failure. No new integration suite.
3. Add tools/qualification/adoption_launcher.py outside the installed package. Keep verification separate from the effect boundary. Use strict absolute canonical inputs, trusted launcher-body and interpreter pins, exact shebang, stable wheel names and full package comparison. Reject shadow candidates before import. Run the verified bin/python under -I -S -B -X pycache_prefix=/dev/null. The -X argument sets the prefix in-process before imports. Verify sys.pycache_prefix equals /dev/null and all isolation flags before inspecting or importing packages. No reliance on environment variables or -B alone. Reject if bypass is inactive. Only then ignore ordinary __pycache__ subdirectories. Reject linked payloads and unrelated files including adjacent sourceless .pyc files. Keep the explicit venv executable path even when its binary is a symlink. Reverify in the child. Use only standard library until both packages pass. Append just the selected site to isolated stdlib paths. Check import origins, the three explicit keyword ports and callable binding. The approved callable and read run in that process. Once only, call the verified main with no injections using argv "aitm --json migrate v0 --dry-run --tip 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 --planning-branch planning --default-branch trunk". No writes, credentials, external sends or forwarded arguments. Capture exact UTF-8 stdout including final LF and require exit zero and SHA-256 b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb. This is the [prior installed result](https://github.com/kburson/aitm/blob/f7258866d3c8f82da3ba2a9c56401936708d6859/.aitm/stories/014/1445/plan/evidence/replay.txt#L3-L6) for that input and Core wheel 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14 from #1445 head 17bd2d0e3dc841df8a728096de2474978027ab92, tree identical to d948ddf54. Report bounded failure reasons and deterministic receipts. No user command passthrough or mutable approval cache.
4. Document the trusted invocation, offline environment, immutable receipt capture and limits in docs/learn/private-build.md. Keep existing rehearsal and hosted checks unchanged. Follow existing test catalog and external-call checks for any required classifications of these specific additions. No gate relaxation. Run focused and adjacent tests, formatting and applicable CI.
5. Under macOS network denial use separate private installations and independently compare the retained wheels against source. First test the real stale same-version build with approved reference wheels. Confirm failure before any read or write. Then run the approved build twice from the pinned repo with a clean environment and compare separate stdout receipts. Preserve the first one. Change only a disposable copy's installed payload and require refusal before dispatch. Also prove an interpreter or launcher mismatch. Record exact build, input pins, outcome, digest, durations, no sends and no launcher switch. If proof fails preserve the boundary. Do not modify the user's installation, PATH, history, issue identities, migration or hosted state.
6. Open a dedicated PR referencing #1446. Record exact base, head and tree, authenticated CI, trusted verification, SAR and separate independent Grok 4.7 High PR XPR. Retain every request, response, disposition, pin and result under #1446 on planning. Revalidate changed heads. Each review has its own 20 rounds. Repeat admission, merge after clearance, verify the delivered tree, sign off with cost evidence, complete housekeeping and reconcile linked PR, issue and Project. Never infer #1402 acceptance.
# Installed adoption preflight · #1446

25 December 2026 UTC. The [baseline](baseline.txt) includes two Core 0.1.0 installations. The selected wheel and the unchanged GitHub wheel matched 291 and 21 source files respectively under packages/{aitm-core,aitm-github}/src at d948ddf54473c4339650adbe1e22c1791306191a. The first isolated test collection failed because the adoption_launcher module did not exist. The final focused run with the existing self-adoption tests passed 16 checks. The locked run with file checks and category tests passed 106. Use the repo and tools/ci in PYTHONPATH for that test collection. An initial run without tools/ci could not resolve file_checks. Both changed Python files pass locked Ruff format and lint. The external-call guard passes against the full base SHA with five exact new sites.

## Real replay

Install the two [pinned wheels](../design/launcher.md) into fresh private uv environments with CPython 3.13.9 and uv pip install --offline --link-mode copy. Compare contents with the independently pinned checkout. From the trusted repository use the procedure in docs/learn/private-build.md. No PATH change, global install or hosted command. Each check uses empty inherited credentials, macOS network denial and no file writes except /dev/null. The caller alone captures output. A preliminary sandbox denied even /dev/null so Git failed check-ref-format. The check refused the resulting integrity error. A network-denied diagnostic control succeeded. The definitive runs below allow only the null device for writes.

| Input | Exit | Record |
|---|---:|---|
| Existing PATH venv 0edce47af26f, supplied by absolute root | 1 | [Stale payload inventory](evidence/stale.stderr) |
| Selected private root | 0 | [First receipt](evidence/first.json) |
| Same selected root again | 0 | [Repeat receipt](evidence/repeat.json) |
| Independent disposable installation before mutation | 0 | [Control receipt](evidence/control.json) |
| Append a comment to disposable aitm_core/cli/app.py | 1 | [Payload bytes](evidence/changed.stderr) |
| Then append a comment to disposable bin/aitm | 1 | [Launcher](evidence/launcher.stderr) |

All refusals produced empty stdout. The unit spy verifies dispatch does not run for these mismatch classes. Both positive receipts are byte-identical and the first receipt still matched its original digest after negative controls. The second location has a distinct location and launcher digest. Every success verified exactly one dry run against 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 and the accepted #1445 output digest. Zero external sends and no native writes in the checks. [Checksums](evidence/SHA256SUMS). This local selection gives no hosted authority.
{"build": "d948ddf54473c4339650adbe1e22c1791306191a", "imports": ["aitm_core", "aitm_github", "aitm_core.cli.app"], "input": "1ceffa1bd4215a40455e4c72bb43c75fa1520b32", "interfaces": ["draft_issuer", "plan_entry_issuer", "projection_reader"], "interpreter": "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a", "launcher": "365f19f5724cac640748b98d647cae593f35c24fd544e88d911d9ad890fa42c8", "location": "48a58a52bbfb9e9197ff71353245dc12dc31c661fd7affc75d3e4d55d02bdc10", "result": "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb", "wheels": {"aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14", "aitm_github-0.2.0-py3-none-any.whl": "a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa"}}
Authenticated hosted CI 29 passes 5 inapplicable skips including all applicable checks passed. CI run 51728400778. Core 51728400922. Required coverage and integration gate 51728400854. Full changes follow.
diff --git a/docs/learn/private-build.md b/docs/learn/private-build.md
index ba12c501927d552c5d73a19fdaf9852b525c3ba2..95b5780ce4e52d0c2c748e82600e25ca7b1e25e3 100644
--- a/docs/learn/private-build.md
+++ b/docs/learn/private-build.md
@@ -87,0 +88,47 @@ Only current successful verification exits zero. Failed checks exit 1, stale inp
+
+## Check the #1446 adoption launcher offline
+
+This one-run macOS arm64 check targets Core and GitHub from source
+`d948ddf54473c4339650adbe1e22c1791306191a`. The reviewed wheel hashes,
+CPython 3.13.9 executable hash and uv script body hash are in
+[the qualification script](../../tools/qualification/adoption_launcher.py).
+Use the retained wheels with those exact hashes. A rebuild or a matching
+version label does not establish that identity.
+
+Use a trusted checkout of the tool with the pinned planning history available.
+Set `TRUSTED_PYTHON` to the absolute path of a trusted CPython 3.13.9,
+`VENV` to the physical root of the selected private uv environment,
+`WHEELS` to the physical directory containing the two reviewed wheels and
+`EVIDENCE` to a fresh private directory outside the checkout. Keep the
+installation and wheels quiescent. The OS, standard library and independently
+qualified third-party dependencies are trusted. The verifier checks the two
+application packages and their imports. It does not audit dependencies or
+protect against a concurrent replacement.
+
+Run from the repository root. The shell retains the first stdout receipt.
+The sandbox denies networking and ordinary file writes, allowing Git to open
+`/dev/null`. Use only a successful, nonempty receipt.
+
+```sh
+(
+  set -euC
+  umask 077
+  check_adoption_launcher() {
+    env -i HOME="$EVIDENCE" PATH=/usr/bin:/bin GIT_OPTIONAL_LOCKS=0 \
+      GIT_ALLOW_PROTOCOL="" GIT_NO_LAZY_FETCH=1 /usr/bin/sandbox-exec \
+      -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' \
+      "$TRUSTED_PYTHON" -I -S -B -X pycache_prefix=/dev/null \
+      tools/qualification/adoption_launcher.py "$VENV" "$WHEELS"
+  }
+  check_adoption_launcher > "$EVIDENCE/first.json"
+  test -s "$EVIDENCE/first.json"
+  check_adoption_launcher > "$EVIDENCE/repeat.json"
+  cmp "$EVIDENCE/first.json" "$EVIDENCE/repeat.json"
+)
+```
+
+The selected interpreter rechecks the installation before loading application
+code. It calls the verified console entry point with no injected services for
+one pinned migration dry run. On failure, retain stderr, inspect the reported
+boundary and stop. A match grants no hosted authority, changes no user launcher
+and cannot authorize a later invocation. Recheck before further work.
diff --git a/tools/ci/category_sweep_catalog.tsv b/tools/ci/category_sweep_catalog.tsv
index 76594c2ac57b0d46443520e1726317705f4230f1..7f33ef7c50a95737b72a30a8a36004f985e55ed3 100644
--- a/tools/ci/category_sweep_catalog.tsv
+++ b/tools/ci/category_sweep_catalog.tsv
@@ -2399,0 +2400,8 @@ tools/board_sync/tests/test_planning_git.py::PlanningGitTests::test_selected_non
+tools/ci/tests/test_adoption_launcher.py::test_import_origin	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_isolation_flags	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_keyword_contract	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_refuse_before_dispatch	local-integration	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_selected_process_is_explicit	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_shadow_refused_before_import	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_single_read_and_refusals	fast-unit	yes	yes
+tools/ci/tests/test_adoption_launcher.py::test_verified_files_repeat	local-integration	yes	yes
diff --git a/tools/ci/external_call_policy.json b/tools/ci/external_call_policy.json
index ea459518d2fc9228650ba83394a27b3fde44b7d8..4822fd0fbd4af51cf7a7b27f950c30adb5fc7eb3 100644
--- a/tools/ci/external_call_policy.json
+++ b/tools/ci/external_call_policy.json
@@ -5,0 +6,5 @@
+    {"site": ["tools/qualification/adoption_launcher.py", "dispatch", "process", "0989b94f4def1995aeee5c522d062b2e883371892eb6c278a0d52dd735c1dcfa"], "reason": "Re-execute only the verified private interpreter with isolated flags and fixed qualification script."},
+    {"site": ["tools/qualification/adoption_launcher.py", "verify_launcher", "filesystem", "24f61104937cade5558f5920dc1082ebabbbb8bee7ad90e9e860bd0b6f4e4a29"], "reason": "Read private interpreter and launcher bytes for the fixed adoption pins."},
+    {"site": ["tools/qualification/adoption_launcher.py", "verify_launcher", "filesystem", "f4ed1e58e0ead9b0774f3d76edbb3afd33bca2d5883a4e165f636df1999f5bfe"], "reason": "Read private interpreter and launcher bytes for the fixed adoption pins."},
+    {"site": ["tools/qualification/adoption_launcher.py", "verify_packages", "filesystem", "989f36a27ae6f7c93df7923a2b09e842135648541d0302129a1ba3cd3814d0d9"], "reason": "Compare reviewed wheel and installed package bytes before import."},
+    {"site": ["tools/qualification/adoption_launcher.py", "verify_packages", "filesystem", "d27f944cc07ed43e113f67faa7431c18454c4a9beb4471bd10235f09a48903d5"], "reason": "Compare reviewed wheel and installed package bytes before import."},
diff --git a/tools/ci/tests/test_adoption_launcher.py b/tools/ci/tests/test_adoption_launcher.py
new file mode 100644
index 0000000000000000000000000000000000000000..d2c06adb8e6698002ad081f3680aa7c74f0b56e6
--- /dev/null
+++ b/tools/ci/tests/test_adoption_launcher.py
@@ -0,0 +1,198 @@
+"""Small independent launch fixtures. Never execute the fake interpreter."""
+
+import sys
+from hashlib import sha256
+from pathlib import Path
+from types import SimpleNamespace
+from zipfile import ZipFile
+
+import pytest
+
+from tools.qualification import adoption_launcher as guard
+
+
+def example(*, draft_issuer=None, plan_entry_issuer=None, projection_reader=None):
+    print("inventory")
+    return 0
+
+
+def test_keyword_contract():
+    guard.check_ports(example)
+
+    def positional(draft_issuer=None, /, **kwargs):
+        pass
+
+    for invalid in (
+        lambda: None,
+        lambda **kwargs: None,
+        positional,
+        lambda draft_issuer=None, plan_entry_issuer=None: None,
+        lambda draft_issuer=None, projection_reader=None: None,
+        lambda plan_entry_issuer=None, projection_reader=None: None,
+        lambda draft_issuer, projection_reader=None, plan_entry_issuer=None: None,
+        lambda other, draft_issuer=None, projection_reader=None, plan_entry_issuer=None: (
+            None
+        ),
+    ):
+        with pytest.raises(ValueError, match="interface"):
+            guard.check_ports(invalid)
+
+
+def test_single_read_and_refusals(monkeypatch):
+    calls = []
+    original = sys.argv
+
+    def read():
+        calls.append(tuple(sys.argv))
+        return example()
+
+    monkeypatch.setattr(guard, "RESULT", sha256(b"inventory\n").hexdigest())
+    receipt = guard.read_once(read)
+    assert receipt == guard.RESULT
+    assert sys.argv is original
+    assert calls == [
+        (
+            "aitm",
+            "--json",
+            "migrate",
+            "v0",
+            "--dry-run",
+            "--tip",
+            "1ceffa1bd4215a40455e4c72bb43c75fa1520b32",
+            "--planning-branch",
+            "planning",
+            "--default-branch",
+            "trunk",
+        )
+    ]
+    for failure in (lambda: 1, lambda: 0):
+        with pytest.raises(ValueError, match="read"):
+            guard.read_once(failure)
+    assert sys.argv is original
+
+
+def test_import_origin():
+    site = Path("/venv/lib/python3.13/site-packages")
+    name = "aitm_core/cli/app.py"
+
+    def check(file):
+        guard.check_origins(
+            {"aitm_core.cli.app": SimpleNamespace(__file__=str(file))}, site, {name}
+        )
+
+    check(site / name)
+    for wrong in (
+        Path("/other") / name,
+        site / "other.py",
+        site / "aitm_core/wrong.py",
+    ):
+        with pytest.raises(ValueError, match="import"):
+            check(wrong)
+
+
+def test_isolation_flags(monkeypatch):
+    monkeypatch.setattr(sys, "pycache_prefix", None)
+    with pytest.raises(ValueError, match="isolation"):
+        guard.check_isolation()
+
+
+@pytest.fixture
+def installation(tmp_path, monkeypatch):
+    root = tmp_path.resolve()
+    bin_dir = root / "bin"
+    bin_dir.mkdir()
+    python = bin_dir / "python"
+    python.write_bytes(b"python")
+    python.chmod(0o700)
+    launcher = bin_dir / "aitm"
+    launcher.write_bytes(f"#!{python}\n".encode() + b"launch")
+    launcher.chmod(0o700)
+    monkeypatch.setattr(guard, "PYTHON", sha256(b"python").hexdigest())
+    monkeypatch.setattr(guard, "LAUNCHER", sha256(b"launch").hexdigest())
+    pkg = root / "lib/python3.13/site-packages/aitm_core"
+    pkg.mkdir(parents=True)
+    (pkg / "__init__.py").write_bytes(b"content")
+    wheel = root / "aitm_core-0.whl"
+    with ZipFile(wheel, "w") as archive:
+        archive.writestr("aitm_core/__init__.py", b"content")
+    monkeypatch.setattr(
+        guard, "WHEELS", {wheel.name: sha256(wheel.read_bytes()).hexdigest()}
+    )
+    return root, pkg
+
+
+def test_verified_files_repeat(installation):
+    root, pkg = installation
+    (pkg / "__pycache__").mkdir()
+    (pkg / "__pycache__/ignored.pyc").write_bytes(b"ignored")
+    assert guard.verify_packages(pkg.parent, root) == {"aitm_core/__init__.py"}
+    assert guard.verify_launcher(root) == guard.verify_launcher(root)
+
+
+def test_refuse_before_dispatch(installation, monkeypatch):
+    root, pkg = installation
+    monkeypatch.setattr(guard, "check_isolation", lambda: None)
+    monkeypatch.setattr(
+        guard, "dispatch", lambda *args: pytest.fail("unexpected dispatch")
+    )
+
+    def refused(reason):
+        with pytest.raises(ValueError, match=reason):
+            guard.qualify(root, root)
+
+    for path, reason in (
+        (root / "bin/python", "interpreter"),
+        (root / "bin/aitm", "launcher"),
+        (root / "aitm_core-0.whl", "wheel"),
+        (pkg / "__init__.py", "payload"),
+    ):
+        raw = path.read_bytes()
+        path.write_bytes(raw + b"changed")
+        refused(reason)
+        path.write_bytes(raw)
+    extra = pkg / "unreviewed.pyc"
+    extra.touch()
+    refused("payload")
+    extra.unlink()
+    original = pkg / "__init__.py"
+    original.unlink()
+    refused("payload")
+    original.symlink_to(root / "bin/python")
+    refused("payload")
+
+
+def test_selected_process_is_explicit(monkeypatch):
+    root = Path("/selection")
+    seen = []
+
+    def observe(executable, args):
+        seen.append((executable, args))
+        raise SystemExit
+
+    monkeypatch.setattr(guard.os, "execv", observe)
+    with pytest.raises(SystemExit):
+        guard.dispatch(root, Path("/wheels"), None, set())
+    ((executable, args),) = seen
+    assert executable == root / "bin/python"
+    assert args[:6] == [
+        str(executable),
+        "-I",
+        "-S",
+        "-B",
+        "-X",
+        "pycache_prefix=/dev/null",
+    ]
+    assert args[-3:] == [str(root), "/wheels", "--selected"]
+
+
+def test_shadow_refused_before_import(monkeypatch):
+    monkeypatch.setattr(sys, "executable", "/selection/bin/python")
+    monkeypatch.setattr(sys, "path", sys.path.copy())
+    monkeypatch.setattr(
+        guard, "find_spec", lambda name: SimpleNamespace(origin="/wrong")
+    )
+    monkeypatch.setattr(
+        guard, "import_module", lambda name: pytest.fail("shadow loaded")
+    )
+    with pytest.raises(ValueError, match="import"):
+        guard.dispatch(Path("/selection"), Path("/wheels"), Path("/site"), set())
diff --git a/tools/qualification/adoption_launcher.py b/tools/qualification/adoption_launcher.py
new file mode 100644
index 0000000000000000000000000000000000000000..e41314100bb065312416e0ff8f16e2373af09b0f
--- /dev/null
+++ b/tools/qualification/adoption_launcher.py
@@ -0,0 +1,250 @@
+"""Qualify one reviewed private installation for a disconnected adoption read."""
+
+import inspect
+import io
+import json
+import os
+import sys
+from contextlib import redirect_stdout
+from hashlib import sha256
+from importlib import import_module
+from importlib.util import find_spec
+from pathlib import Path
+from zipfile import ZipFile
+
+BUILD = "d948ddf54473c4339650adbe1e22c1791306191a"
+PYTHON = "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a"
+LAUNCHER = "f430f746ca3a57eb562d7f2f73e23a18311894235505e17174d7d221b84bc7b4"
+WHEELS = {
+    "aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14",
+    "aitm_github-0.2.0-py3-none-any.whl": "a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa",
+}
+TIP = "1ceffa1bd4215a40455e4c72bb43c75fa1520b32"
+RESULT = "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb"
+PORTS = ("draft_issuer", "plan_entry_issuer", "projection_reader")
+FLAGS = ("-I", "-S", "-B", "-X", "pycache_prefix=/dev/null")
+
+
+class Mismatch(ValueError):
+    """Only fixed boundary names may appear in the public diagnostic."""
+
+
+def require(condition, boundary):
+    if not condition:
+        raise Mismatch(boundary)
+
+
+def check_isolation():
+    flags = sys.flags
+    require(
+        flags.isolated
+        and flags.no_site
+        and flags.dont_write_bytecode
+        and sys.pycache_prefix == "/dev/null"
+        and sys.version_info[:3] == (3, 13, 9),
+        "interpreter isolation",
+    )
+
+
+def verify_launcher(root):
+    python = root / "bin/python"
+    launcher = root / "bin/aitm"
+    require(
+        python.is_file()
+        and os.access(python, os.X_OK)
+        and sha256(python.read_bytes()).hexdigest() == PYTHON,
+        "interpreter",
+    )
+    require(
+        launcher.is_file()
+        and launcher.resolve() == launcher
+        and os.access(launcher, os.X_OK),
+        "launcher",
+    )
+    raw = launcher.read_bytes()
+    shebang, _, body = raw.partition(b"\n")
+    require(
+        shebang == b"#!" + os.fsencode(python) and sha256(body).hexdigest() == LAUNCHER,
+        "launcher",
+    )
+    return sha256(raw).hexdigest()
+
+
+def payload_files(directory):
+    for path in directory.iterdir():
+        require(not path.is_symlink(), "payload link")
+        if path.is_dir():
+            # check_isolation has already redirected all cache reads to /dev/null.
+            if path.name != "__pycache__":
+                yield from payload_files(path)
+        else:
+            require(path.is_file(), "payload type")
+            yield path
+
+
+def verify_packages(site, wheels):
+    require(site.is_dir() and site.resolve() == site, "payload site")
+    verified = set()
+    for name, digest in WHEELS.items():
+        wheel = wheels / name
+        require(wheel.is_file() and not wheel.is_symlink(), "wheel")
+        raw = wheel.read_bytes()
+        require(sha256(raw).hexdigest() == digest, "wheel digest")
+        package = name.split("-", 1)[0]
+        root = site / package
+        require(root.is_dir() and not root.is_symlink(), "payload root")
+        with ZipFile(io.BytesIO(raw)) as archive:
+            expected = {
+                n
+                for n in archive.namelist()
+                if n.startswith(package + "/") and not n.endswith("/")
+            }
+            actual = {p.relative_to(site).as_posix() for p in payload_files(root)}
+            require(expected and actual == expected, "payload inventory")
+            for member in sorted(expected):
+                require(
+                    (site / member).read_bytes() == archive.read(member),
+                    "payload bytes",
+                )
+        verified.update(expected)
+    return verified
+
+
+def check_origins(modules, site, verified):
+    for name, module in modules.items():
+        if name.partition(".")[0] not in ("aitm_core", "aitm_github"):
+            continue
+        stem = name.replace(".", "/")
+        allowed = {stem + ".py", stem + "/__init__.py"} & verified
+        require(
+            getattr(module, "__file__", None) in {str(site / p) for p in allowed},
+            "import origin",
+        )
+
+
+def check_ports(main):
+    signature = inspect.signature(main)
+    for name in PORTS:
+        port = signature.parameters.get(name)
+        require(
+            port
+            and port.kind in (port.KEYWORD_ONLY, port.POSITIONAL_OR_KEYWORD)
+            and port.default is None,
+            "interface " + name,
+        )
+    try:
+        signature.bind()
+    except TypeError as exc:
+        raise Mismatch("interface defaults") from exc
+
+
+def read_once(main):
+    output = io.StringIO()
+    saved = sys.argv
+    try:
+        sys.argv = [
+            "aitm",
+            "--json",
+            "migrate",
+            "v0",
+            "--dry-run",
+            "--tip",
+            TIP,
+            "--planning-branch",
+            "planning",
+            "--default-branch",
+            "trunk",
+        ]
+        with redirect_stdout(output):
+            code = main()
+    finally:
+        sys.argv = saved
+    digest = sha256(output.getvalue().encode()).hexdigest()
+    require(code == 0 and digest == RESULT, "read result")
+    return digest
+
+
+def dispatch(root, wheels, site, verified):
+    python = root / "bin/python"
+    if sys.executable != str(python):
+        # The new interpreter repeats every check before loading any application code.
+        os.execv(
+            python,
+            [
+                str(python),
+                *FLAGS,
+                str(Path(__file__).resolve()),
+                str(root),
+                str(wheels),
+                "--selected",
+            ],
+        )
+    sys.path.append(str(site))
+    imports = ("aitm_core", "aitm_github", "aitm_core.cli.app")
+    for name in imports:
+        spec = find_spec(name)
+        member = name.replace(".", "/") + (
+            ".py" if name.endswith(".app") else "/__init__.py"
+        )
+        require(
+            spec and spec.origin == str(site / member) and member in verified,
+            "import " + name,
+        )
+        import_module(name)
+    main = sys.modules["aitm_core.cli.app"].main
+    check_origins(sys.modules, site, verified)
+    check_ports(main)
+    result = read_once(main)
+    check_origins(sys.modules, site, verified)
+    return {"imports": imports, "interfaces": PORTS, "input": TIP, "result": result}
+
+
+def qualify(root, wheels):
+    check_isolation()
+    for path in (root, wheels):
+        require(
+            path.is_absolute() and path.resolve() == path and path.is_dir(), "location"
+        )
+    launcher = verify_launcher(root)
+    site = root / "lib/python3.13/site-packages"
+    verified = verify_packages(site, wheels)
+    return {
+        "build": BUILD,
+        "location": sha256(os.fsencode(root)).hexdigest(),
+        "interpreter": PYTHON,
+        "launcher": launcher,
+        "wheels": WHEELS,
+        **dispatch(root, wheels, site, verified),
+    }
+
+
+if __name__ == "__main__":
+    boundary = "unavailable input"
+    try:
+        args = sys.argv[1:]
+        require(
+            len(args) == 2
+            or (
+                len(args) == 3
+                and args[2] == "--selected"
+                and sys.executable == str(Path(args[0]) / "bin/python")
+            ),
+            "invocation",
+        )
+        receipt = qualify(Path(args[0]), Path(args[1]))
+    except Mismatch as exc:
+        boundary = str(exc)
+    except (
+        OSError,
+        RuntimeError,
+        ImportError,
+        ValueError,
+        AttributeError,
+        TypeError,
+    ) as exc:
+        boundary = type(exc).__name__
+    else:
+        print(json.dumps(receipt, sort_keys=True))
+        raise SystemExit(0)
+    print(json.dumps({"expected_build": BUILD, "mismatch": boundary}), file=sys.stderr)
+    raise SystemExit(1)
END-1446-508
