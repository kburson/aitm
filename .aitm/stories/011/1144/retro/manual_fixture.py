"""Manual-directive control with local work and a separate voluntary timing write."""
import json
import os
from pathlib import Path
import subprocess
import sys

def git(root, *args):
    git_env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_ALLOW_PROTOCOL": "file"}
    return subprocess.check_output(["git", "-C", str(root), *args], text=True, env=git_env).strip()

def observe(root, event, data):
    with (root / "independent.jsonl").open("a") as stream:
        stream.write(json.dumps({"event": event, **data}) + "\n")

def execute(root, phase, capture):
    if phase == "pickup":
        root.mkdir()
        git(root, "init", "-q", "-b", "trunk")
        git(root, "config", "user.email", "fixture@example.invalid")
        git(root, "config", "user.name", "Fixture")
        git(root, "commit", "-q", "--allow-empty", "-m", "Fixture baseline")
        observe(root, "pickup", {"phase": "dev"})
    else:
        (root / "deliverable.txt").write_text("fixture delivered\n")
        git(root, "add", "deliverable.txt")
        git(root, "commit", "-q", "-m", "Deliver fixture")
        observe(root, "done", {"phase": "done", "commit_subject": git(root, "log", "-1", "--format=%s")})
    if capture:
        with (root / "capture.jsonl").open("a") as stream:
            stream.write(json.dumps({"capture": phase}) + "\n")

if __name__ == "__main__":
    execute(Path(sys.argv[1]), sys.argv[2], sys.argv[3] == "capture")
