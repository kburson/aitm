from tests.performance.c52_performance_budgets import (
    _walk,
    _isolated_git,
    policy_inputs,
    _cli,
)
import pytest
import json
import os
from pathlib import Path

d = Path(os.environ["D"])


class Temp:
    def mktemp(self, name):
        p = d / name
        p.mkdir()
        return p


with pytest.MonkeyPatch.context() as m:
    _isolated_git(m)
    review = policy_inputs.__wrapped__(Temp())[1]
    data = {}
    for case in ["backlog", "development"]:
        w = _walk(d / case, review)
        if case == "development":
            w.pickup()
        _, res = _cli(w, "index", "rebuild", *w.read_flags)
        data[case] = [
            str(w.root),
            w.story,
            list(map(str, w.read_flags)),
            res["read"]["tree"],
        ]
        (d / "walk.json").write_text(json.dumps(data))
