"""Group archived invocations while keeping exact argv evidence and lineage."""
import csv
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

OID = re.compile(r"(?<![A-Za-z0-9])[0-9a-f]{40}(?:[0-9a-f]{24})?(?![A-Za-z0-9])")
TEMP = re.compile(r"/(?:private/)?var/folders/[^/]+/[^/]+/T/|/(?:private/)?tmp/")
FIXTURE = re.compile(r"(?:pytest-of-[^/]+/pytest-\d+/)?test_[^/]+\d+(?=/|$)")
LIVE = {
    "cat-file", "check-ref-format", "commit-tree", "diff-tree", "fetch", "hash-object",
    "ls-remote", "ls-tree", "merge-base", "push", "read-tree", "remote", "rev-list",
    "rev-parse", "show-ref", "symbolic-ref", "update-index", "update-ref", "write-tree",
}
UNRESOLVED = {
    "worktree": "linked-worktree lifetime and porcelain protocol",
    "merge-tree": "synthetic merge tree and conflict framing",
    "log": "history or UID lookup semantics to compare with rev-list",
    "show": "raw commit/body selection to compare with cat-file",
    "ls-files": "index versus working tree path framing",
    "diff": "status and binary/text path framing",
}
SETUP = {"init", "clone", "config", "add", "commit", "mktree", "branch", "switch", "pull"}
MODES = {
    "cat-file": ("--batch-check", "--batch", "-t", "-p", "-e", "commit", "blob", "tree"),
    "check-ref-format": ("--branch", "--normalize", "--allow-onelevel"),
    "rev-parse": ("--is-shallow-repository", "--show-object-format", "--git-common-dir", "--absolute-git-dir",
                  "--show-toplevel", "--is-inside-work-tree", "--git-dir", "--abbrev-ref", "--verify"),
    "remote": ("get-url", "set-url", "add", "remove"),
    "ls-tree": ("--name-only", "--full-tree", "-z"),
    "merge-base": ("--is-ancestor", "--octopus", "--all"),
    "push": ("--force-with-lease", "--porcelain", "--dry-run"),
    "update-ref": ("--stdin", "--no-deref", "-d"),
    "update-index": ("--index-info", "--cacheinfo", "--add"),
    "worktree": ("add", "list", "remove", "prune", "lock", "unlock", "move"),
}

def shape(argv):
    return tuple(
        "<cwd>" if i and argv[i-1] == "-C" else
        FIXTURE.sub("<test-dir>", TEMP.sub("<tmp>/", OID.sub("<oid>", arg)))
        for i, arg in enumerate(argv)
    )

def mode(name, argv):
    try:
        tail = argv[argv.index(name)+1:]
    except ValueError:
        return "default"
    for flag in MODES.get(name, ()):
        if flag in tail or any(arg.startswith(flag + "=") for arg in tail):
            return flag
    return "default"

def disposition(depth, family):
    if depth:
        return "Git-owned child; budget with parent"
    if family in LIVE:
        return "Selected mode proposed for live probe; other modes mocked or unresolved"
    if family in SETUP:
        return "Fixture setup; use seeded bytes where possible"
    if family in UNRESOLVED:
        return "Needs runtime-necessity analysis: " + UNRESOLVED[family]
    return "Mock or stub; review call sites before removal"

def main(source, output):
    buckets = {}
    for line in gzip.open(source, "rt"):
        row=json.loads(line)
        depth = "child" if row["depth"] else "direct"
        family=row["command"]
        argv=tuple(row["argv"])
        one_mode=mode(family,argv)
        for group in ("ALL", one_mode):
            key=(depth, family, group)
            hits, literal, normalized, exits, tests = buckets.setdefault(key,(Counter(), set(),set(),Counter(),Counter()))
            hits["calls"] += 1
            literal.add(argv)
            normalized.add(shape(argv))
            exits[row["exit"]] += 1
            tests[row["test"]] += 1

    with output.open("w",newline="") as dest:
        writer=csv.writer(dest)
        writer.writerow(("depth","family","mode","calls","literal_vectors","normalized_vectors","exit_statuses","test_nodes","top_test","top_test_calls","proposed_disposition"))
        for (depth,family,group),(hits,literal,normalized,exits,tests) in sorted(buckets.items(),key=lambda row:(row[0][0]=="child",row[0][2]!="ALL",-row[1][0]["calls"],row[0])):
            (test, count),=tests.most_common(1)
            writer.writerow((depth,family,group,hits["calls"],len(literal),len(normalized),json.dumps(exits,sort_keys=True),len(tests),test,count,disposition(depth=="child",family)))
    for depth in ("direct","child"):
        selected = [row for key,row in buckets.items() if key[0]==depth and key[2]=="ALL"]
        print(depth, "families",len(selected), "selected mode rows",sum(key[0]==depth and key[2]!="ALL" for key in buckets), "calls",sum(x[0]["calls"] for x in selected),"literal vectors",sum(len(x[1]) for x in selected),"normalized vectors",sum(len(x[2]) for x in selected))

if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
