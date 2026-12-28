"""Exercise separate processes sharing the same fresh ledger for each round."""

from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory
import runpy

fixture = runpy.run_path("packages/aitm-core/tests/unit/test_hosted_dispatch_ledger.py")
Ledger = fixture["DispatchLedger"]
scope = fixture["scope"].__wrapped__()


def prepare(root):
    claim = Ledger(root).prepare(scope)
    return claim


if __name__ == "__main__":
    with ProcessPoolExecutor(4, mp_context=get_context("spawn")) as pool:
        for _ in range(500):
            with TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                results = list(pool.map(prepare, [root] * 8))
                first = results[0]
                assert all(claim == first for claim in results)
                assert Ledger(root).recover(first)
    print("500 shared-ledger rounds passed")
