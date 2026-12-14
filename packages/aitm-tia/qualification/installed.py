"""Run from an isolated installation with the C95 fixture beside the tests."""

import json
import os
import subprocess
import sys
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from aitm_core.ext.registry import load_extensions
from aitm_core.verification.selection import resolve_test_selection

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
from test_core import fixture  # noqa: E402


def smoke():
    policy, request = fixture()
    data = json.dumps(
        {
            "schema": "aitm-tia/v1",
            "base": request.base.tree,
            "tree": request.manifest.source.tree,
            "request": request.digest,
            "changes": ["app/main.py"],
            "inventory": ["qa/test.py", "qa/other.py"],
            "mandatory": [],
            "readers": {},
            "owners": {"app/main.py": ["qa/test.py"]},
            "uncertainty": [],
        }
    ).encode()
    with TemporaryDirectory() as directory:
        path = Path(directory) / "example.json"
        path.write_bytes(data)
        pin = sha256(data).hexdigest()
        os.environ.update(AITM_TIA_EVIDENCE=str(path), AITM_TIA_SHA256=pin)
        result = resolve_test_selection(request, policy, load_extensions(policy))
        if (
            result.command != "uv run pytest -- qa/test.py"
            or result.provider_version != version("aitm-tia")
        ):
            raise ValueError(result)
        cli = Path(sys.executable).with_name("aitm-tia")
        output = subprocess.check_output([cli, path, "--sha256", pin])
        if json.loads(output)["obligations"] != ["qa/test.py"]:
            raise ValueError(output)
        print(
            version("aitm-tia"),
            version("aitm-core"),
            result.mode,
            result.request_digest,
        )


if __name__ == "__main__":
    smoke()
