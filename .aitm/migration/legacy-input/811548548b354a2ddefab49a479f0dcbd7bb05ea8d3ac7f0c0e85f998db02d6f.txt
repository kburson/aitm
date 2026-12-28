import collections
import hashlib
import json
import subprocess
import sys

from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0

for name, x in json.load(open("../q.json"))["historical"].items():
    p = x["planning"]
    i = inventory_v0(p)
    m = map_v0(i)
    for y in i, m:
        print(
            name,
            [(k, len(v)) for k, v in y if isinstance(v, tuple)],
            collections.Counter(b.code for b in y.blockers),
            y.blockers[:1],
        )
    subprocess.run(
        [
            sys.executable,
            "-m",
            "tools.story_dashboard.snapshot",
            "--repo",
            ".",
            "--commit",
            p,
            "--as-of",
            x["as_of_utc"],
            "--output",
            "../" + name,
        ],
        check=True,
    )
    for f in ("snapshot", "validation"):
        assert (
            hashlib.sha256(
                open("../" + name + "/" + f + ".json", "rb").read()
            ).hexdigest()
            == x[f + "_sha256"]
        )
    print(name, "matched")
