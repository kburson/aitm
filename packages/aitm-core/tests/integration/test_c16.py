"""Shared installed CLI helper for legacy integration callers."""

import json
from pathlib import Path
from subprocess import run
from sys import executable

from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c11 import repository as repository

PLAN = ".aitm/stories/000/16/plan/current.md"


def cli(root, *args):
    result = run(
        (str(Path(executable).with_name("aitm")), "--json", *args),
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    return json.loads(result.stdout)
