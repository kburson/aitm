"""Bounded local Git experiment for #631. Never uses the checked-out project."""
from collections import Counter
from hashlib import sha1
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import base64
import json
import os
import subprocess
import sys
import zlib

BASE_BYTES = b"fixture blob\x00\n"
CUSTODY = b'{"claim":"fixture-claim","disposition":"issued","issue":42,"reservation":"fixture-reservation"}\n'
ACTOR = b"Fixture <fixture@example.invalid> 946684800 +0000"
ENTRY = b"case[1].txt"
RECORD = b"custody [16].jsonl"
REF = "refs/heads/records"
CUSTODY_REF = "refs/heads/custody"
MISSING = "0" * 40
CAPS = {"init": 2, "rev-parse": 4, "show-ref": 2, "symbolic-ref": 2, "check-ref-format": 2,
        "merge-base": 3, "ls-tree": 2, "cat-file": 2, "rev-list": 1, "remote": 1,
        "ls-remote": 3, "fetch": 1, "push": 2, "read-tree": 1, "hash-object": 1,
        "update-index": 1, "write-tree": 1, "diff-tree": 1, "commit-tree": 1, "update-ref": 2}
GIT = "/usr/bin/git"

def store(kind, body, repo=None):
    raw = kind + f" {len(body)}\0".encode() + body
    digest = sha1(raw).hexdigest()
    if repo is not None:
        path = repo / "objects" / digest[:2] / digest[2:]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(zlib.compress(raw))
    return digest

def entry(name, blob):
    return b"100644 " + name + b"\0" + bytes.fromhex(blob)

def commit(tree, title, parent=None, repo=None):
    parents = b"" if parent is None else f"parent {parent}\n".encode()
    body = f"tree {tree}\n".encode() + parents
    body += b"author " + ACTOR + b"\ncommitter " + ACTOR + b"\n\n" + title + b"\n"
    return store(b"commit", body, repo)

def side(repo, value, title, parent=None):
    blob = store(b"blob", value, repo)
    tree = store(b"tree", entry(ENTRY, blob), repo)
    return commit(tree, title, parent, repo), tree, blob

def expected_custody(base, base_blob):
    blob = store(b"blob", CUSTODY)
    tree = store(b"tree", entry(ENTRY, base_blob) + entry(RECORD, blob))
    return commit(tree, b"AITM spike custody", base), tree, blob

def trace_summary(path, *, complete=False):
    records = [json.loads(line) for line in path.read_text().splitlines()]
    starts = {r["sid"]: r for r in records if r["event"] == "start"}
    names = {r["sid"]: r["name"] for r in records if r["event"] == "cmd_name"}
    exits = {r["sid"]: r["code"] for r in records if r["event"] == "exit"}
    assert starts.keys() <= exits.keys()
    # Error paths can exit before cmd_name. Preserve their exact argv-derived family.
    def command(sid, argv):
        if sid in names:
            return names[sid]
        if "-C" in argv:
            offset = argv.index("-C") + 2
            return argv[offset + (argv[offset] == "--literal-pathspecs")]
        return Path(argv[0]).name.removeprefix("git-")
    direct = Counter()
    children = Counter()
    for sid, row in starts.items():
        (children if "/" in sid else direct)[command(sid, row["argv"])] += 1
    if complete:
        assert direct == CAPS, (direct, CAPS)
    return direct, children, {r["exe"] for r in records if r["event"] == "version"}

def main(out):
    out.mkdir(mode=0o700)
    trace = out / "git-trace.jsonl"
    runs = []
    inputs = {name: os.defpath if name == "PATH" else "C" for name in ("PATH", "LANG")}
    inputs.update(
        GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
        GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1", GIT_TRACE2_EVENT=str(trace),
        GIT_TRACE2_EVENT_BRIEF="1", GIT_AUTHOR_NAME="Fixture", GIT_COMMITTER_NAME="Fixture",
        GIT_AUTHOR_EMAIL="fixture@example.invalid", GIT_COMMITTER_EMAIL="fixture@example.invalid",
        GIT_AUTHOR_DATE="@946684800 +0000", GIT_COMMITTER_DATE="@946684800 +0000",
    )
    used = Counter()
    def no_network(event, args):
        if event == "socket.connect":
            raise RuntimeError("Network is disabled for the spike.")
    sys.addaudithook(no_network)
    with TemporaryDirectory(prefix="aitm-spike-631-") as scratch:
        root = Path(scratch).resolve()
        home = root / "home"
        home.mkdir()
        inputs["HOME"] = str(home)
        inputs["XDG_CONFIG_HOME"] = str(home)
        candidate, shared = (root / name for name in ("candidate.git", "shared folder.git"))
        def git(repo, family, *args, code=0, data=None, index=False, literal=False):
            assert repo in (candidate, shared)
            assert family in CAPS and used[family] < CAPS[family] and used.total() < 60
            used[family] += 1
            env = inputs | ({"GIT_INDEX_FILE": str(root / "custody.index")} if index else {})
            argv = [GIT, "-C", str(repo)]
            if literal:
                argv.append("--literal-pathspecs")
            argv.extend((family, *args))
            start = perf_counter()
            result = subprocess.run(argv, input=data, capture_output=True, env=env, cwd=root)
            encode = lambda value: base64.b64encode(value).decode() if value is not None else None
            runs.append({"family": family, "argv": argv, "stdin_b64": encode(data),
                         "expected_status": code, "status": result.returncode,
                         "stdout_b64": encode(result.stdout), "stderr_b64": encode(result.stderr),
                         "seconds": perf_counter() - start})
            (out / "calls.json").write_text(json.dumps(runs, indent=2) + "\n")
            direct, children, _ = trace_summary(trace)
            measured = direct + children
            assert direct == used, (direct, used)
            assert measured.total() <= 100 and max(measured.values()) < 10, measured
            assert result.returncode == code, (argv, result)
            return result.stdout
        for repo in (candidate, shared):
            repo.mkdir()
            git(repo, "init", "--bare", "--object-format=sha1")
            config = ("[core]\n\trepositoryformatversion = 0\n\tbare = true\n\thooksPath = /dev/null\n"
                      "[credential]\n\thelper =\n[maintenance]\n\tauto = false\n[gc]\n\tauto = 0\n"
                      "[fetch]\n\twriteCommitGraph = false\n[transfer]\n\tunpackLimit = 100\n")
            if repo == candidate:
                config += f'[remote "origin"]\n\turl = {shared}\n'
            (repo / "config").write_text(config)
            (repo / "HEAD").write_text(f"ref: {REF}\n")
        base, tree, blob = side(candidate, BASE_BYTES, b"base")
        assert side(shared, BASE_BYTES, b"base")[0] == base
        winner, _, _ = side(candidate, b"Stop wins\n", b"stop", base)
        loser, _, _ = side(candidate, b"stale admission\n", b"admit", base)
        unrelated, _, _ = side(candidate, b"other root\n", b"unrelated")
        for repo, ref, value in ((candidate, REF, loser), (shared, REF, base), (candidate, CUSTODY_REF, base)):
            (repo / ref).write_text(value + "\n")
        text = lambda value: value.encode() + b"\n"
        assert git(candidate, "rev-parse", "--show-object-format") == b"sha1\n"
        assert git(candidate, "rev-parse", "--quiet", "--verify", f"{base}^{{tree}}") == text(tree)
        assert git(candidate, "rev-parse", "--quiet", "--verify", f"{MISSING}^{{tree}}", code=1) == b""
        assert git(candidate, "symbolic-ref", "-q", "HEAD") == text(REF)
        assert git(candidate, "symbolic-ref", "-q", REF, code=1) == b""
        git(candidate, "check-ref-format", REF)
        git(candidate, "check-ref-format", "refs/heads/invalid..ref", code=1)
        git(candidate, "merge-base", "--is-ancestor", base, winner)
        git(candidate, "merge-base", "--is-ancestor", winner, loser, code=1)
        assert git(candidate, "merge-base", winner, unrelated, code=1) == b""
        tree_row = b"100644 blob " + blob.encode() + b"\t" + ENTRY + b"\0"
        assert git(candidate, "ls-tree", "-r", "-z", "--full-tree", tree) == tree_row
        assert git(candidate, "ls-tree", "-z", tree, "--", ENTRY.decode(), literal=True) == tree_row
        assert git(candidate, "rev-list", "--reverse", "--topo-order", "--parents", winner) == (
            text(base) + text(f"{winner} {base}")
        )
        assert git(candidate, "remote", "get-url", "--", "origin") == text(str(shared))
        assert git(candidate, "ls-remote", "--refs", "--exit-code", "--", str(shared), REF) == text(f"{base}\t{REF}")
        absent = "refs/heads/absent"
        assert git(candidate, "ls-remote", "--refs", "--exit-code", "--", str(shared), absent, code=2) == b""
        missing_remote = root / "missing.git"
        assert git(candidate, "ls-remote", "--refs", "--exit-code", "--", str(missing_remote), REF, code=128) == b""
        fetch_ref = "refs/aitm/candidates/spike"
        git(candidate, "fetch", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head",
            "--no-auto-maintenance", "--refmap=", "--", str(shared), f"+{REF}:{fetch_ref}")
        assert (candidate / fetch_ref).read_text() == base + "\n"
        for source, code in ((winner, 0), (loser, 1)):
            response = git(candidate, "push", "--porcelain", f"--force-with-lease={REF}:{base}", "--",
                           str(shared), f"{source}:{REF}", code=code)
            assert (b"[rejected]" in response and b"stale info" in response) if code else b"Done" in response
        assert git(shared, "show-ref", "--verify", "--hash", REF) == text(winner)
        git(shared, "show-ref", "--verify", "--quiet", absent, code=1)
        assert git(candidate, "rev-parse", "--verify", REF) == text(loser)
        expected, written_tree, custody_blob = expected_custody(base, blob)
        plan = (Path(__file__).resolve().parent / "plan.md").read_text()
        assert expected in plan
        git(candidate, "read-tree", tree, index=True)
        assert git(candidate, "hash-object", "-w", "--stdin", data=CUSTODY) == text(custody_blob)
        git(candidate, "update-index", "-z", "--index-info",
            data=b"100644 " + custody_blob.encode() + b"\t" + RECORD + b"\0", index=True)
        assert git(candidate, "write-tree", index=True) == text(written_tree)
        assert git(candidate, "diff-tree", "-r", "--no-renames", "--no-commit-id", "--name-only",
                   "-z", tree, written_tree) == RECORD + b"\0"
        assert git(candidate, "commit-tree", written_tree, "-p", base, "-m", "AITM spike custody") == text(expected)
        git(candidate, "update-ref", "--no-deref", CUSTODY_REF, expected, base)
        git(candidate, "update-ref", "--no-deref", CUSTODY_REF, loser, base, code=128)
        batch = [CUSTODY_REF.encode() + b":" + RECORD, blob.encode(), tree.encode(), MISSING.encode()]
        root_tree_bytes = entry(ENTRY, blob)
        def frame(object_id, kind, content):
            return object_id.encode() + b" " + kind + b" " + str(len(content)).encode() + b"\n" + content + b"\n"
        expected_batch = (frame(custody_blob, b"blob", CUSTODY) + frame(blob, b"blob", BASE_BYTES)
                          + frame(tree, b"tree", root_tree_bytes) + MISSING.encode() + b" missing\n")
        assert git(candidate, "cat-file", "--batch", data=b"\n".join(batch) + b"\n") == expected_batch
        assert git(candidate, "cat-file", "-t", base) == b"commit\n"
        direct, children, versions = trace_summary(trace, complete=True)
        (out / "summary.json").write_text(json.dumps({
            "direct": direct, "child": children, "total": (direct + children).total(),
            "git_versions": sorted(versions), "custody_commit": expected,
            "platform": sys.platform, "elapsed_git_seconds": sum(row["seconds"] for row in runs),
        }, indent=2) + "\n")
        assert store(b"commit", b"bad") != expected
    print((out / "summary.json").read_text())

if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
