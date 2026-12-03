import io
import json
import sys
from pathlib import Path

import pytest


def test_native_client_launch_preserves_callback_stream_and_reaps(
    tmp_path, monkeypatch
):
    from aitm_usage.client_runtime import (
        ClientCommand,
        NativeCallbackInput,
        NativeClientLauncher,
    )
    from aitm_usage.process_identity import read_process_identity

    monkeypatch.setenv("AITM_AMBIENT_TEST_VALUE", "must not be inherited")
    launcher = NativeClientLauncher()
    callback = NativeCallbackInput()
    executable = Path(sys.executable).resolve(strict=True)
    code = (
        "import json, os, sys; "
        "print(json.dumps({'scope': os.environ['AITM_TEST_SCOPE'], "
        "'ambient': os.environ.get('AITM_AMBIENT_TEST_VALUE'), "
        "'directory': os.getcwd(), 'stdin': sys.stdin.read()}))"
    )
    command = ClientCommand(
        executable, ("-I", "-S", "-c", code), tmp_path, {"AITM_TEST_SCOPE": "fixture"}
    )
    with (tmp_path / "callback").open("w+b") as output:
        with launcher.start(command, output, output) as child:
            assert child.wait(timeout=10) == 0
        output.seek(0)
        data = callback.read(output, 4096)
    assert json.loads(data) == {
        "scope": "fixture",
        "ambient": None,
        "directory": str(tmp_path.resolve()),
        "stdin": "",
    }
    with pytest.raises(ValueError, match="limit"):
        callback.read(io.BytesIO(b"x" * 2), 1)

    pending = ClientCommand(
        executable, ("-I", "-S", "-c", "import time; time.sleep(60)"), tmp_path, {}
    )
    with (tmp_path / "pending").open("w+b") as output:
        with pytest.raises(RuntimeError, match="fixture interrupted"):
            with launcher.start(pending, output, output) as child:
                assert child.poll() is None
                raise RuntimeError("fixture interrupted")
        assert child.poll() is not None
        assert read_process_identity(child.pid) is None
