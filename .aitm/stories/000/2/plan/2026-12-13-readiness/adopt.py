import json
import sys
import tempfile
from pathlib import Path

from tests.integration.test_v0_cutover import (
    WORKFLOW,
    LegacyFixture,
    Repository,
    _clone,
    _indexed_stories,
    commit,
    git,
    migrate,
    prepare,
    workflow,
)
from tests.support.c07 import settings_at

d = Path(tempfile.mkdtemp(dir=Path.cwd()))
print(d)
tip = json.load(open("q.json"))["historical"][sys.argv[1]]["planning"]
w = d / "writer"
git(d, "init", "-b", "trunk", str(w))
git(w, "fetch", str(Path("reader").resolve()), tip + ":refs/heads/planning")
root = git(w, "rev-list", "--max-parents=0", tip)
p = w / ".aitm.toml"
p.write_text(settings_at("a" * 40).replace('branch = "records"', 'branch = "planning"'))
commit(w, "Disposable template")


def run(r):
    assert not r.returncode, (r.stderr[:1200], r.stdout[:500])
    return json.loads(r.stdout)


a = run(prepare(w, tip))
print("prepare", a.get("blockers"))
p.write_text(
    p.read_text()
    .replace("fixture-store", a["store_uuid"])
    .replace("a" * 40, root)
    .replace("[store]\n", '[store]\nremote = "origin"\n')
    + f'\n[store.legacy_root]\nroot_commit = "{root}"\napproved_tip = "{tip}"\nadapter_version = "aitm-v0/v1"\nallowed_deviations = ["legacy-bucket-alias"]\n'
)
f = w / WORKFLOW
f.parent.mkdir(parents=True)
f.write_bytes(
    workflow(
        (
            "backlog",
            "refine",
            "design",
            "ready-for-plan",
            "plan",
            "ready-for-dev",
            "dev",
            "test",
            "review",
            "done",
        ),
        design="design",
        dev="dev",
    )
)
commit(w, "Disposable policy")
o = d / "origin.git"
git(d, "init", "--bare", str(o))
git(w, "remote", "add", "origin", str(o))
git(w, "push", "origin", "trunk", "planning")
preview = run(migrate(w, "--dry-run", "--tip", tip))["predicted_output"]
print("preview", preview["status"])
assert preview["status"] == "available"
result = run(migrate(w, "--apply", "--expected-tip", tip))
assert result["payload_tree_hash"] == preview["payload_tree_hash"]
fresh = _clone(LegacyFixture(w, o, tip), "fresh")
replay = run(migrate(fresh, "--apply", "--expected-tip", tip))
assert replay["replayed"] and replay["landed"] == result["landed"]
print("replay", result["landed"])
for r in (w, fresh):
    repo = Repository(r, "refs/heads/planning")
    print(
        _indexed_stories(
            repo,
            result["landed"],
            d / (r.name + ".sqlite"),
            (111, 181) if sys.argv[1] == "epic" else (111,),
        )
    )
