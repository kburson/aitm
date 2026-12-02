"""Shared installed CLI helpers for legacy integration callers."""

import json
import subprocess
from pathlib import Path
from sys import executable
from textwrap import dedent

import pytest

DEFAULT = "refs/heads/trunk"
RECORDS = "refs/heads/project/records"


def git(root, *args):
    return subprocess.check_output(
        ("git", "-C", str(root), *args), stderr=subprocess.PIPE, text=True
    ).strip()


def init(root, *args):
    process = subprocess.run(
        (
            str(Path(executable).with_name("aitm")),
            "init",
            "--json",
            *args,
        ),
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    return process.returncode, json.loads(process.stdout)


@pytest.fixture
def repository(tmp_path):
    git(tmp_path, "init", "-q", "-b", "trunk")
    git(tmp_path, "config", "user.name", "C11 fixture")
    git(tmp_path, "config", "user.email", "fixture@example.invalid")
    git(tmp_path, "commit", "--allow-empty", "-qm", "Code root")
    return tmp_path


@pytest.fixture
def policy_inputs(tmp_path_factory):
    inputs = tmp_path_factory.mktemp("install-inputs")
    review = inputs / "review.toml"
    review.write_text(
        dedent("""\
        [review]
            schema = "aitm.review-policy/v1"
        id = "disposable-test"
        [review.documents]
        binding = "exact-content"
        design_coverage = "own-document"
        design = ["xpr"]
        plan = ["sar"]
        assurances = ["declared-manual"]
        [review.source]
        record_schema = "aitm.source-review/v1"
        independence = "distinct-session"
        assurances = ["declared-manual"]
        [review.exceptions]
        enabled = false
        """)
    )
    workflow = inputs / "workflow.toml"
    workflow.write_text(
        dedent("""\
        schema = "aitm.workflow/v1"
        id = "disposable"
        contract = "fixture.installation/v1"
        [lifecycle]
        terminal = "done"
        non_delivery = "done"
        reopen_design = "design"
        reopen_plan = "plan"
        [recovery]
        design_rework = "design"
        implementation_rework = "dev"
        trip = "plan"
        scope_pivot = "plan"
        """)
        + "".join(
            f'\n[[states]]\nid = "{state}"\nlabel = "{state.title()}"\n'
            for state in ("design", "plan", "dev", "done")
        )
    )
    return ("--review-policy", str(review), "--workflow", str(workflow))
