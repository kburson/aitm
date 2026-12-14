import pytest


@pytest.fixture
def evidence():
    return {
        "schema": "aitm-tia/v1",
        "base": "a" * 40,
        "tree": "b" * 40,
        "changes": ["src/cost.ts"],
        "inventory": ["check:smoke", "cost spec", "other"],
        "mandatory": ["check:smoke"],
        "readers": {"src/cost.ts": ["lib/api.ts"]},
        "owners": {"lib/api.ts": ["cost spec"]},
        "uncertainty": [],
    }
