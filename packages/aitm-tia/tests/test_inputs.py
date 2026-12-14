import json
from hashlib import sha256

import pytest


def parse(data, pin=None):
    from aitm_tia.inputs import load

    return load(data, pin or sha256(data).hexdigest())


@pytest.mark.parametrize(
    "path,test", [("src/cost.ts", "cost spec"), ("app/service.py", "qa/test.py::test")]
)
def test_literal_layout(evidence, path, test):
    evidence.update(
        changes=[path],
        inventory=[test],
        mandatory=[],
        readers={},
        owners={path: [test]},
    )
    assert parse(json.dumps(evidence).encode()).owners[path] == [test]


@pytest.mark.parametrize(
    "patch",
    [
        {"schema": "future"},
        {"tree": "bad"},
        {"changes": ["../x"]},
        {"mandatory": ["unknown"]},
        {"changes": ["/x"]},
        {"owners": {"x": ["bad"]}},
        {"extra": True},
        {"inventory": []},
        {"inventory": ["dup", "dup"]},
        {"readers": {"x": ["a//b"]}},
        {"changes": []},
        {"changes": ["src/cost.ts", "src/cost.ts"]},
        {"mandatory": [""]},
        {"changes": [42]},
    ],
)
def test_invalid_evidence(evidence, patch):
    with pytest.raises(ValueError):
        parse(json.dumps(evidence | patch).encode())


def test_pin_binds_inventory(evidence):
    data = json.dumps(evidence).encode()
    with pytest.raises(ValueError):
        parse(data.replace(b"other", b"new"), sha256(data).hexdigest())


def test_duplicate_key(evidence):
    with pytest.raises(ValueError):
        parse(b'{"changes":[],' + json.dumps(evidence).encode()[1:])
