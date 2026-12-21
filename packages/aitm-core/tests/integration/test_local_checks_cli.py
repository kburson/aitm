"""Real CLI dispatch and disposable Git with injected build and hosted reads."""

import json
import subprocess
import sys
from dataclasses import asdict, replace
from hashlib import sha256
from unittest.mock import Mock, patch
from uuid import uuid4

from typer.testing import CliRunner

from aitm_core.cli.app import build_cli
from aitm_core.local_checks import inputs, runner
from aitm_core.local_checks.inputs import (
    Build,
    Conflict,
    HostedFacts,
    Issue,
    Selection,
    Unavailable,
)
from aitm_core.local_checks.journal import Journal


def test_fresh_local_cli(tmp_path, monkeypatch):
    base = tmp_path.resolve()
    root = base / "repo"
    root.mkdir()
    monkeypatch.chdir(root)

    def git(*args):
        return (
            subprocess.check_output(
                [
                    "git",
                    "-c",
                    "user.name=fixture",
                    "-c",
                    "user.email=a@example.test",
                    "-c",
                    "commit.gpgsign=false",
                    *args,
                ],
                cwd=root,
            )
            .decode()
            .strip()
        )

    git("init", "-b", "trunk")
    git("remote", "add", "origin", "https://github.com/kburson/aitm")
    project = str(uuid4())
    (root / "aitm.user.toml").write_text(f"""[store]
uuid="{project}"
repository="kburson/aitm"
code_repository="kburson/aitm"
remote="origin"
branch="planning"
trunk="trunk"
[extensions]
enabled=["github"]
[test]
command="uv run --locked --all-packages python -m pytest packages/aitm-core/tests/unit"
""")
    git("add", ".")
    git("commit", "-qm", "code")
    head = git("rev-parse", "HEAD")
    git("switch", "-qc", "planning")

    def issue(n):
        url = f"https://github.com/kburson/aitm/issues/{n}"
        parent = None if n == 1 else 1
        data = dict(
            schema="aitm.story/v0",
            id=n,
            title="Title",
            issue=url,
            state="backlog",
            parent=parent,
            children=[2, 3] if n == 1 else [],
            blocking=[3] if n == 2 else [],
            priority="P3",
            rank=330,
            estimate={"size": "M", "agent-hours": 4},
        )
        data["blocked-by"] = [2] if n == 3 else []
        d = root / f".aitm/stories/000/{n}"
        d.mkdir(parents=True)
        body = "Intro\n## Acceptance\ncheck"
        (d / "story.md").write_text(
            f"---\n{json.dumps(data)}\n---\n\n# Title\n\n{body}\n"
        )

        def event(kind, **kw):
            return json.dumps(dict(v=0, type="core." + kind, story=n, data=kw)) + "\n"

        (d / "events.jsonl").write_text(
            event("story.graduated", issue=url, parent=parent)
            + event("state.entered", state="backlog")
        )
        return Issue(
            n,
            100 + n,
            url,
            "Title",
            "open",
            sha256(body.encode()).hexdigest(),
            sha256(b"check").hexdigest(),
        )

    parent, target, dependent = map(issue, (1, 2, 3))
    git("add", "-f", ".aitm")
    git("commit", "-qm", "planning")
    planning = git("rev-parse", "HEAD")
    git("switch", "-q", "trunk")
    for name in ("journal", "enrollment"):
        (base / name).mkdir(mode=0o700)
    build = Build(base / "manifest", "a" * 64, "b" * 64, "c" * 64)
    selection = Selection(
        root, build, project, 42, head, planning, head, git("rev-parse", "HEAD^{tree}")
    )
    profile = base / "profile"
    profile.touch(mode=0o600)
    config = dict(
        selection=asdict(selection),
        actor=7,
        item=91,
        cli=base / "gh",
        cli_digest="a" * 64,
        home=base,
        parent=[1, 101],
        target=[2, 102],
        dependent=[3, 103],
        journal=base / "journal",
        enrollment=base / "enrollment",
    )
    profile.write_text(json.dumps(config, default=str))
    facts = HostedFacts(
        42,
        head,
        planning,
        7,
        target,
        parent,
        dependent,
        91,
        tuple(
            dict(
                status="Backlog", priority="P3", size="M", rank=330, estimate=4
            ).items()
        ),
    )
    calls = []
    fault = None

    def factory(p):
        r = Mock()
        r.read.return_value = replace(facts)
        r.read.side_effect = fault
        calls.append(r)
        return r

    monkeypatch.setattr(inputs, "_verify_build", Mock())
    monkeypatch.setattr(runner, "_verify_build", Mock())
    cycle = str(uuid4())

    def invoke(action, code=0, *, restart=False):
        args = ["--json", "local", action, "2", "--profile", str(profile)]
        if action != "inspect":
            args += ["--check", "identity", "--cycle", cycle]
        if restart:
            proc = subprocess.run(
                [sys.executable, "-I", "-B", __file__, *args],
                cwd=root,
                input=json.dumps(asdict(facts)),
                capture_output=True,
                text=True,
                timeout=60,
                env={"HOME": str(base), "PATH": "/usr/bin:/bin"},
            )
            assert proc.returncode == code, (proc.stdout, proc.stderr)
            return json.loads(proc.stdout)["evidence"]
        result = CliRunner().invoke(
            build_cli(local_reader=factory), args, catch_exceptions=False
        )
        assert result.exit_code == code, result.output
        assert "private diagnostic" not in result.output
        return json.loads(result.stdout)["evidence"]

    evidence = invoke("inspect")
    assert len(calls) == 2 and not list((base / "journal").iterdir())
    config["inspected"] = next(
        x.split()[1] for x in evidence if x.startswith("fingerprint ")
    )
    identity = config["identity"] = runner._hash(
        "local-check/v1",
        "identity",
        config["inspected"],
        str(root),
        "exact installed identity",
    )
    profile.write_text(json.dumps(config, default=str))
    j = Journal(base / "journal", base / "enrollment", project)
    j.create()
    invoke("verify", 5)
    assert "replay" not in invoke("check")
    before = [f.read_bytes() for d in (j.root, j.enrollment) for f in d.iterdir()]
    assert "current" in invoke("verify")[0]
    assert "replay" in invoke("check")
    assert len(calls) == 14
    assert "current" in invoke("verify", restart=True)[0]
    config["identity"] = "f" * 64
    profile.write_text(json.dumps(config, default=str))
    invoke("check", 2, restart=True)
    config["identity"] = identity
    profile.write_text(json.dumps(config, default=str))
    assert "replay" in invoke("check", restart=True)
    fault = Conflict("private diagnostic")
    invoke("check", 2)
    fault = Unavailable("private diagnostic")
    for action in ("inspect", "check", "verify"):
        invoke(action, 5)
    assert before == [
        f.read_bytes() for d in (j.root, j.enrollment) for f in d.iterdir()
    ]
    assert not git("status", "--porcelain")


if __name__ == "__main__":
    # Only the provider facts cross the process boundary. Reopen all local state.
    from aitm_core.cli import local_checks
    from aitm_core.cli.app import main

    row = json.load(sys.stdin)
    for key in ("parent", "target", "dependent"):
        row[key] = Issue(**row[key])
    row["fields"] = tuple(map(tuple, row["fields"]))
    with (
        patch.object(inputs, "_verify_build"),
        patch.object(runner, "_verify_build"),
        patch.object(
            local_checks._InstalledReader,
            "read",
            side_effect=lambda: HostedFacts(**row),
        ),
    ):
        sys.exit(main())
