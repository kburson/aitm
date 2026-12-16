"""Keep native runner queues outside the story dependency graph."""

from pathlib import Path

from ruamel.yaml import YAML


def test_story_jobs_only_use_linux():
    directory = Path(__file__).resolve().parents[3] / ".github/workflows"
    workflows = {
        path.name: YAML(typ="safe").load(path) for path in directory.glob("*.y*ml")
    }
    pending = [
        name
        for name, workflow in workflows.items()
        if set([workflow["on"]] if isinstance(workflow["on"], str) else workflow["on"])
        & {"pull_request", "pull_request_target", "push", "merge_group", "workflow_run"}
    ]
    visited = set()
    while pending:
        name = pending.pop()
        if name in visited:
            continue
        visited.add(name)
        for key, job in workflows[name]["jobs"].items():
            if "uses" in job:
                assert job["uses"].startswith("./.github/workflows/")
                pending.append(Path(job["uses"]).name)
                continue
            runner = job["runs-on"]
            if runner in ("ubuntu-24.04", "ubuntu-latest"):
                continue
            if (name, key) == ("core-post-release.yml", "host"):
                assert job["if"].startswith(
                    "github.event_name == 'workflow_dispatch' &&"
                )
                continue
            assert (
                runner
                == "${{ matrix.host == 'linux' && 'ubuntu-24.04' || 'macos-26' }}"
            )
            assert job["strategy"]["matrix"] == {
                "host": """${{ fromJSON(github.event_name == 'pull_request' && '["linux"]' || '["linux","darwin"]') }}"""
            }
