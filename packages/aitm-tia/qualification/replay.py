"""Replay #423 producer facts against the independent recorded probe outputs."""

import gzip
import json
import sys
from hashlib import sha256
from pathlib import Path

from aitm_tia.selection import select

PINS = {
    "add": "e926614b09e8c05c01ab891728ed2d175661216f88dba259ea639e4ce3bae3f2",
    "clean": "05911eec5acc50b68515bfef4c494ee09d32b20b77e121561d861ae429cca017",
    "delete": "6dbd86969cdf7ffe6d2ecc69b48d7c0334f936171a715013c65d25a2767e8646",
    "docs": "52349fc426585aa9129b05ff006a052455ea2af557473d75e6c7e675e219a478",
    "dynamic": "b31820b15d33a062aa3f3a9202b39ca827b62c20edf23639bdcb0c7563076429",
    "leaf": "2fb8eb4664b706adff0d5f39627231cd69ae4b035820b7472f75190cb7cfb62a",
    "rename": "305800747cc07ecf7b0f6c8fe957398216980c4f5389af65aea7b1ae9cd54f01",
    "shared": "a26cad241cbfcb04448ad463b5d4f6a2458019e490e586070df34a07481954d1",
    "transitive": "6623a207827b62d16326a4b765ca9694243e2c5ce9eea49e5669a26b70762a1d",
}


def replay(root):
    for case, pin in PINS.items():
        raw = (root / f"{case}-structured.json.gz").read_bytes()
        if sha256(raw).hexdigest() != pin:
            raise ValueError(f"wrong #423 receipt for {case}")
        receipt = json.loads(gzip.decompress(raw))
        expected = receipt["expectation.json"]
        identity = receipt["identity.json"]
        path = identity["path"]
        # These uncertainty classes are from the #423 protocol and static witnesses.
        risks = {
            "docs": "unclassified",
            "dynamic": "dynamic-import",
            "transitive": "dynamic-import",
            "shared": "shared-conftest",
            "add": "inventory changed",
            "rename": "obligations removed",
            "delete": "obligations removed",
        }
        evidence = {
            "schema": "aitm-tia/v1",
            "base": "d61ec613938ee9936df8c4e5f1b7a6ea28cd1d75",
            "tree": identity["tree"],
            "changes": [path] if path else [],
            "inventory": [
                item for lane in expected["collected"].values() for item in lane
            ],
            "mandatory": expected["mandatory"],
            "readers": {},
            "owners": {path: expected["behavior"]} if expected["behavior"] else {},
            "uncertainty": [risks[case]] if case in risks else [],
        }
        data = json.dumps(evidence).encode()
        decision = select(data, sha256(data).hexdigest())
        oracle = receipt["probe.stdout"]["plan"]
        observed = [row["nodeid"] for row in oracle["selected"]]
        if decision.mode != oracle["mode"] or sorted(decision.obligations) != sorted(
            observed
        ):
            raise ValueError(f"selection mismatch for {case}")
        print(case, decision.mode, len(observed), decision.digest)


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
