import json
from hashlib import sha256
from unittest.mock import patch


def test_advisory_json(evidence, capsys):
    from aitm_tia.cli import main

    data = json.dumps(evidence).encode()
    with patch("pathlib.Path.read_bytes", return_value=data):
        main(["input.json", "--sha256", sha256(data).hexdigest()])
    assert json.loads(capsys.readouterr().out)["obligations"] == [
        "check:smoke",
        "cost spec",
    ]
