import json
from hashlib import sha256

import pytest


def decide(evidence, pin=None):
    from aitm_tia.selection import select

    data = json.dumps(evidence).encode()
    return select(data, pin or sha256(data).hexdigest())


def test_transitive_and_mandatory_in_inventory_order(evidence):
    evidence["readers"]["lib/api.ts"] = ["src/cost.ts"]
    assert decide(evidence).obligations == ("check:smoke", "cost spec")


@pytest.mark.parametrize(
    "change",
    [
        {"changes": ["unknown", "src/cost.ts"]},
        {"uncertainty": ["dynamic-import"]},
        {"uncertainty": ["inventory drift"]},
        {"readers": {"src/cost.ts": ["lib/api.ts", "unbounded"]}},
        {"readers": {"src/cost.ts": ["src/cost.ts"]}},
        {"mandatory": [], "changes": [], "base": "b" * 40},
    ],
)
def test_full_inventory_on_uncertainty(evidence, change):
    result = decide(evidence | change)
    assert result.mode == "full" and result.reason
    assert result.obligations == tuple(evidence["inventory"])


@pytest.mark.parametrize("pin", ["0" * 64, None])
def test_never_pass_untrusted_ids(evidence, pin):
    result = decide(evidence | {"schema": "unknown"}, pin)
    assert result.mode == "full" and result.obligations == ()


def test_shared_reader(evidence):
    evidence["changes"].append("other")
    evidence["owners"]["other"] = ["cost spec", "other"]
    assert decide(evidence).obligations == tuple(evidence["inventory"])
