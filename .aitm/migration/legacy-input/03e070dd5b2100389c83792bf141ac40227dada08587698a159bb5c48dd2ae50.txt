import hashlib
import json
import subprocess
import sys
from pathlib import Path

from aitm_core.store.objects import Repository

for name in sys.argv[1:]:
    d = Path(name)
    repo = Repository(d, "refs/heads/planning")

    def get(p):
        return subprocess.check_output(["git", "-C", str(d), "show", "planning:" + p])

    rec = json.loads(get(".aitm/migration-receipt.json"))
    archive = json.loads(get(".aitm/migration/legacy-input/index.json"))["files"]
    original = rec["input_hashes"]
    tip = rec["input_tip"]
    tree = repo.commit_tree_oid(repo.resolve_commit_ref("refs/heads/planning"))
    names = {p: archive.get(p, {}).get("copy", p) for p in original}
    recovered = repo.read_blobs(tree, tuple(sorted(set(names.values()))))
    assert all(
        hashlib.sha256(recovered[path]).hexdigest() == original[p]
        for p, path in names.items()
    )
    assert (
        subprocess.check_output(["git", "-C", str(d), "rev-parse", "planning^"])
        .decode()
        .strip()
        == tip
    )
    print(tip, len(original), rec["deviations"], rec["payload_tree_hash"])
    if tip.startswith("3a28"):
        for s in (181, *range(186, 194)):
            p = f".aitm/stories/001/{s}/events.jsonl"
            print(
                s,
                recovered[names[p]].count(b"story-timing-receipt"),
                get(p).count(b"story-timing-receipt"),
            )
