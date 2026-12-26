Round 7/20 of the SAME #1457 source XPR. NO tools, shell, files, external access, delegation or tool requests. Codex author, Grok 4.7 High reviewer. The first request lacked a verdict. All 6 ordered chunks are exact concatenable bytes of full-1.diff for head cefec159c90944f6863cea0654e8423705509b17 against base 8620726aa297177c963ebdc5da6d9f9e75466b2d.
Transmission only. Retain part 6 of 6 for the final review. Reply only with ACK-6 and the last sentinel, without analysis or tools. Do not attempt verdict until all six parts have arrived and I explicitly request it.
BEGIN-6
diff --git a/tools/ci/path_map.py b/tools/ci/path_map.py
new file mode 100644
index 0000000000000000000000000000000000000000..5e5f27ab71413b168b58d9c747af13637db8bdc1
--- /dev/null
+++ b/tools/ci/path_map.py
@@ -0,0 +1,484 @@
+"""Select PR tests using a reviewed base map and the two exact Git trees."""
+
+import argparse
+import json
+import os
+import re
+import shutil
+import subprocess
+from dataclasses import dataclass
+from hashlib import sha256
+from pathlib import Path
+from select import select as read_ready
+from time import monotonic
+
+MAP_PATH = "tools/ci/path_map.json"
+SELECTOR_PATH = "tools/ci/path_map.py"
+MAP_SCHEMA = "aitm.path-map/v2"
+SELECTION_SCHEMA = "aitm.path-selection/v2"
+_PACKAGE = "packages/aitm-usage/"
+_EXTRA_CONSUMERS = {
+    ".github/workflows/ci.yml",
+    "tools/ci/pytest_evidence.py",
+    "tools/ci/tests/test_cli_evidence.py",
+}
+_COMPARE_FILE_LIMIT = 300
+
+
+def full_suite_needed(event, mode, cache_hit):
+    """Whether a narrowed PR needs its extra full suite."""
+    if event == "push" or mode == "full":
+        return False
+    if mode not in {"mapped", "checks"} or cache_hit not in {True, False}:
+        return True
+    return not cache_hit
+
+
+def _digest(value, size):
+    return isinstance(value, str) and re.fullmatch(rf"[0-9a-f]{{{size}}}", value)
+
+
+def cache_key(pull_number, selection, *, base, policy):
+    """A successful full run applies only to this PR and selection context."""
+    key = selection.get("key") if isinstance(selection, dict) else None
+    if (
+        type(pull_number) is not int
+        or pull_number <= 0
+        or not _digest(base, 40)
+        or not _digest(policy, 64)
+        or not _digest(key, 64)
+    ):
+        raise ValueError("invalid full-suite cache key")
+    return f"pr-{pull_number}-full-v2-{base}-{policy}-{key}"
+
+
+def _json_digest(value):
+    return sha256(
+        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
+    ).hexdigest()
+
+
+def paths_from_compare(document):
+    """Retain both names of a move and reject incomplete compare responses."""
+    files = document.get("files") if isinstance(document, dict) else None
+    if not isinstance(files, list) or len(files) >= _COMPARE_FILE_LIMIT:
+        return None
+    paths = []
+    for item in files:
+        if not isinstance(item, dict):
+            return None
+        name = item.get("filename")
+        if not isinstance(name, str) or not name:
+            return None
+        paths.append(name)
+        if "previous_filename" in item or item.get("status") in {"renamed", "copied"}:
+            previous = item.get("previous_filename")
+            if not isinstance(previous, str) or not previous:
+                return None
+            paths.append(previous)
+    return paths
+
+
+def _unsafe(path):
+    return (
+        not isinstance(path, str)
+        or "\\" in path
+        or any(part in {"", ".", ".."} for part in path.split("/"))
+    )
+
+
+def _names(values):
+    return (
+        isinstance(values, list)
+        and all(isinstance(item, str) and item for item in values)
+        and len(set(values)) == len(values)
+    )
+
+
+def _validate_map(document):
+    if not isinstance(document, dict) or document.get("schema") != MAP_SCHEMA:
+        raise ValueError("invalid path map")
+    for key in ("full_prefixes", "full_names"):
+        if not _names(document.get(key)):
+            raise ValueError("invalid full-suite policy")
+    rules = document.get("rules")
+    children = document.get("children")
+    if (
+        not isinstance(rules, list)
+        or not isinstance(children, dict)
+        or not children
+        or any(not label or _unsafe(path) for label, path in children.items())
+    ):
+        raise ValueError("invalid path map")
+    declared = set()
+    for rule in rules:
+        path = rule.get("prefix") if isinstance(rule, dict) else None
+        if (
+            _unsafe(path)
+            or path in declared
+            or not isinstance(rule.get("reason"), str)
+            or not rule["reason"]
+            or "tests" in rule
+            and (
+                not _names(rule["tests"])
+                or any(_unsafe(test) for test in rule["tests"])
+            )
+            or rule.get("tests")
+            and not _digest(rule.get("consumer_digest"), 64)
+        ):
+            raise ValueError("invalid or duplicate path rule")
+        declared.add(path)
+
+
+class TrustedGitError(ValueError):
+    """The trusted Git executable or its bounded result was unavailable."""
+
+
+@dataclass(frozen=True, slots=True)
+class GitTreeEntry:
+    path: bytes
+    mode: str
+    kind: str
+    object_id: str
+
+
+class TrustedGit:
+    """Read exact Git objects from trusted system Git without ambient Git settings."""
+
+    def __init__(self, root: Path, *, executable: Path | None = None):
+        if executable is None:
+            selected = shutil.which("git", path=os.defpath)
+            executable = Path(selected) if selected else None
+        if executable is None or not executable.is_absolute():
+            raise TrustedGitError("an absolute trusted Git executable is required")
+        self.root = root
+        self.executable = executable
+        self.environment = {
+            "PATH": os.defpath,
+            "LC_ALL": "C",
+            "GIT_ALLOW_PROTOCOL": "",
+            "GIT_ATTR_NOSYSTEM": "1",
+            "GIT_CONFIG_GLOBAL": os.devnull,
+            "GIT_CONFIG_NOSYSTEM": "1",
+            "GIT_NO_LAZY_FETCH": "1",
+            "GIT_NO_REPLACE_OBJECTS": "1",
+            "GIT_TERMINAL_PROMPT": "0",
+        }
+
+    def _read(self, *args: str, maximum: int = 64 << 20) -> bytes:
+        deadline = monotonic() + 90
+        output = bytearray()
+        try:
+            with subprocess.Popen(
+                [
+                    self.executable,
+                    "--no-optional-locks",
+                    "--no-pager",
+                    "-c",
+                    "core.fsmonitor=false",
+                    *args,
+                ],
+                cwd=self.root,
+                env=self.environment,
+                stdin=subprocess.DEVNULL,
+                stdout=subprocess.PIPE,
+                stderr=subprocess.DEVNULL,
+            ) as process:
+                try:
+                    while True:
+                        remaining = deadline - monotonic()
+                        if (
+                            remaining <= 0
+                            or not read_ready([process.stdout], [], [], remaining)[0]
+                        ):
+                            raise TrustedGitError("trusted Git read timed out")
+                        data = os.read(
+                            process.stdout.fileno(),
+                            min(65536, maximum + 1 - len(output)),
+                        )
+                        if not data:
+                            break
+                        output.extend(data)
+                        if len(output) > maximum:
+                            raise TrustedGitError(
+                                "trusted Git output exceeded its limit"
+                            )
+                    if process.wait(timeout=max(0, deadline - monotonic())):
+                        raise TrustedGitError("trusted Git read failed")
+                finally:
+                    if process.poll() is None:
+                        process.kill()
+        except (OSError, subprocess.TimeoutExpired) as error:
+            raise TrustedGitError("trusted Git read could not complete") from error
+        return bytes(output)
+
+    @staticmethod
+    def _exact(revision: str) -> str:
+        if not _digest(revision, 40):
+            raise TrustedGitError("an exact Git revision is required")
+        return revision
+
+    def _oid(self, *args: str) -> str:
+        raw = self._read(*args, maximum=4096)
+        if not re.fullmatch(rb"[0-9a-f]{40}\n", raw):
+            raise TrustedGitError("trusted Git returned an invalid object ID")
+        return raw[:-1].decode("ascii")
+
+    def head(self) -> str:
+        return self._oid("rev-parse", "HEAD")
+
+    def fetched_commit(self) -> str:
+        return self._oid("rev-parse", "FETCH_HEAD")
+
+    def private_commit(self, ref: str) -> str:
+        if re.fullmatch(r"refs/aitm/board-fetch/[0-9a-f]{32}", ref) is None:
+            raise TrustedGitError("expected a private planning fetch ref")
+        return self._oid("rev-parse", "--verify", f"{ref}^{{commit}}")
+
+    def tree(self, revision: str) -> str:
+        return self._oid("rev-parse", f"{self._exact(revision)}^{{tree}}")
+
+    def parents(self, revision: str) -> tuple[str, ...]:
+        raw = self._read(
+            "show", "-s", "--format=%P", self._exact(revision), maximum=4096
+        )
+        parents = tuple(raw.decode("ascii").split())
+        return tuple(self._exact(parent) for parent in parents)
+
+    def raw_tree(self, revision: str, *paths: str, maximum: int = 64 << 20) -> bytes:
+        return self._read(
+            "--literal-pathspecs",
+            "ls-tree",
+            "--full-tree",
+            "-rz",
+            self._exact(revision),
+            "--",
+            *paths,
+            maximum=maximum,
+        )
+
+    def entries(
+        self, revision: str, *paths: str, maximum: int = 64 << 20
+    ) -> tuple[GitTreeEntry, ...]:
+        data = self.raw_tree(revision, *paths, maximum=maximum)
+        if data and not data.endswith(b"\0"):
+            raise TrustedGitError("trusted Git returned incomplete tree entries")
+        entries = []
+        for line in data.split(b"\0")[:-1]:
+            metadata, path = line.split(b"\t", 1)
+            mode, kind, blob = metadata.decode("ascii").split()
+            entries.append(GitTreeEntry(path, mode, kind, self._exact(blob)))
+        return tuple(entries)
+
+    def tracked_paths(self) -> tuple[bytes, ...]:
+        if (
+            self._read(
+                "rev-parse", "--is-inside-work-tree", "--show-prefix", maximum=4096
+            )
+            != b"true\n\n"
+        ):
+            raise TrustedGitError("--root must be the Git repository root")
+        return tuple(
+            name
+            for name in self._read("ls-files", "-z", "--cached").split(b"\0")
+            if name
+        )
+
+    def blob(self, object_id: str) -> bytes:
+        return self._read("cat-file", "blob", self._exact(object_id))
+
+    def hash_file(self, executable: Path) -> str:
+        return self._oid("hash-object", "--no-filters", "--", str(executable))
+
+    def status(self) -> bytes:
+        return self._read(
+            "status", "--porcelain", "--untracked-files=no", maximum=1 << 20
+        )
+
+    def archive(self, revision: str) -> bytes:
+        return self._read("archive", self._exact(revision), maximum=256 << 20)
+
+    def raw_diff(self, base: str, tested: str) -> bytes:
+        return self._read(
+            "diff",
+            "--raw",
+            "-z",
+            "--no-renames",
+            "--no-ext-diff",
+            self._exact(base),
+            self._exact(tested),
+        )
+
+
+def read_tree(revision):
+    return {
+        entry.path.decode("utf-8"): {
+            "mode": entry.mode,
+            "type": entry.kind,
+            "sha": entry.object_id,
+        }
+        for entry in TrustedGit(Path.cwd()).entries(revision)
+    }
+
+
+def consumer_digest(entries, input_path, full_names):
+    """Bind each declaration to the audited package and canonical CI consumers."""
+    inventory = [
+        [path, entry["mode"], entry["sha"]]
+        for path, entry in sorted(entries.items())
+        if path != input_path
+        and entry["type"] != "tree"
+        and (
+            path.startswith(_PACKAGE)
+            or path in _EXTRA_CONSUMERS
+            or path.rsplit("/", 1)[-1] in full_names
+        )
+    ]
+    return _json_digest(inventory)
+
+
+def _regular(entry):
+    return entry.get("type") == "blob" and entry.get("mode") in {"100644", "100755"}
+
+
+def _path_disposition(path, rule, base, candidate, document):
+    if path.rsplit("/", 1)[-1] in document["full_names"] or path.startswith(
+        tuple(document["full_prefixes"])
+    ):
+        return "full", "CI control or shared setup", []
+    if rule is None:
+        return "full", "unclassified input", []
+    if "tests" not in rule:
+        return "full", rule["reason"], []
+    if base is None or candidate is None:
+        return "full", "missing exact tree inputs", []
+    prior, current = base.get(path, {}), candidate.get(path, {})
+    if not (_regular(prior) and _regular(current) and prior["mode"] == current["mode"]):
+        return "full", "added, removed or changed file type or mode", []
+    tests = sorted(rule["tests"])
+    if not tests:
+        return "checks", rule["reason"], []
+    if any(not _regular(candidate.get(test, {})) for test in tests):
+        return "full", "selected test module is missing or non-regular", []
+    if consumer_digest(base, path, document["full_names"]) != rule["consumer_digest"]:
+        return "full", "audited consumer scope changed", []
+    return "mapped", rule["reason"], tests
+
+
+def select(paths, document, *, base=None, candidate=None):
+    """Explain each changed path and fall back if any input is uncertain."""
+    try:
+        _validate_map(document)
+    except ValueError:
+        return _selection("full", [], [], {}, "invalid trusted path map")
+    if not paths or any(_unsafe(path) for path in paths):
+        return _selection("full", [], [], document["children"], "incomplete path input")
+    rules = {rule["prefix"]: rule for rule in document["rules"]}
+    evidence = []
+    for path in sorted(set(paths)):
+        disposition, reason, tests = _path_disposition(
+            path, rules.get(path), base, candidate, document
+        )
+        evidence.append(
+            {"path": path, "disposition": disposition, "reason": reason, "tests": tests}
+        )
+    full = any(row["disposition"] == "full" for row in evidence)
+    tests = [] if full else sorted({test for row in evidence for test in row["tests"]})
+    mode = "full" if full else "mapped" if tests else "checks"
+    return _selection(mode, tests, evidence, document["children"])
+
+
+def _selection(mode, tests, paths, children, reason=None):
+    result = {
+        "schema": SELECTION_SCHEMA,
+        "mode": mode,
+        "tests": tests,
+        "key": "full"
+        if mode == "full"
+        else _json_digest({"mode": mode, "tests": tests}),
+        "source": "base",
+        "children": children,
+        "paths": paths,
+    }
+    if reason:
+        result["reason"] = reason
+    return result
+
+
+def _files(entries):
+    return {
+        path: {key: entry[key] for key in ("mode", "type", "sha")}
+        for path, entry in entries.items()
+        if entry["type"] != "tree"
+    }
+
+
+def select_trees(base, candidate, document):
+    base = _files(base)
+    candidate = _files(candidate)
+    paths = [
+        path
+        for path in base.keys() | candidate.keys()
+        if base.get(path) != candidate.get(path)
+    ]
+    return select(paths, document, base=base, candidate=candidate)
+
+
+def select_candidate(base_oid, pull_number, base, candidate, document):
+    selection = select_trees(base, candidate, document)
+    if selection["mode"] != "full":
+        policy = _json_digest([base[path]["sha"] for path in (SELECTOR_PATH, MAP_PATH)])
+        selection["cache_key"] = cache_key(
+            pull_number, selection, base=base_oid, policy=policy
+        )
+    return selection
+
+
+class _PathMapFilesystem:
+    """Read the specified CLI input as UTF-8 with normal newline handling."""
+
+    @staticmethod
+    def read_utf8(path: Path) -> str:
+        return path.read_text(encoding="utf-8")
+
+
+_filesystem = _PathMapFilesystem()
+
+
+def main(argv=None):
+    parser = argparse.ArgumentParser(description=__doc__)
+    parser.add_argument("--map", required=True, type=Path)
+    source = parser.add_mutually_exclusive_group(required=True)
+    source.add_argument("--changed-from", type=Path)
+    source.add_argument("--compare", type=Path)
+    source.add_argument("--base")
+    parser.add_argument("--candidate")
+    parser.add_argument("--pull-number", type=int)
+    args = parser.parse_args(argv)
+    try:
+        document = json.loads(_filesystem.read_utf8(args.map))
+    except (OSError, ValueError):
+        document = None
+    if args.base:
+        if args.candidate is None or args.pull_number is None:
+            parser.error("--base requires --candidate and --pull-number")
+        result = select_candidate(
+            args.base,
+            args.pull_number,
+            read_tree(args.base),
+            read_tree(args.candidate),
+            document,
+        )
+    else:
+        paths = (
+            paths_from_compare(json.loads(_filesystem.read_utf8(args.compare)))
+            if args.compare
+            else _filesystem.read_utf8(args.changed_from).splitlines()
+        )
+        result = select(paths, document)
+    print(json.dumps(result, sort_keys=True))
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/uv.lock b/uv.lock
new file mode 100644
index 0000000000000000000000000000000000000000..dcb1afe1066134d56c162fcb85752472aaeb054d
--- /dev/null
+++ b/uv.lock
@@ -0,0 +1,8 @@
+version = 1
+revision = 3
+requires-python = ">=3.13"
+
+[[package]]
+name = "fixture-board-preview"
+version = "0.1.0"
+source = { virtual = "." }
END-PART-6-cefec159c90944f6863cea0654e8423705509b17
