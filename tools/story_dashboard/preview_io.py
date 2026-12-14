"""Private, isolated preview reader and destination locking adapters."""

import fcntl
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from .snapshot import _git_env, external_output_path

# Both pinned revisions expose the same in-memory reader interface. Strip the
# current directory, Python environment, site packages and checkout bytecode.
_RUN_READER = """
import hashlib, sys
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from dashboard.snapshot import _build, _canonical, read_tree
tree=read_tree(Path(sys.argv[1]),sys.argv[2],datetime.fromisoformat(sys.argv[3]))
snapshot,report=_build(tree,None)
payload=_canonical(snapshot)
report["snapshot_sha256"]=hashlib.sha256(payload).hexdigest()
sys.stdout.buffer.write(payload+_canonical(report))
"""


def run_reader(files, repo, pin, cutoff):
    with tempfile.TemporaryDirectory() as directory:
        package = Path(directory) / "dashboard"
        package.mkdir()
        (package / "__init__.py").touch()
        for name, raw in files.items():
            (package / f"{name}.py").write_bytes(raw)
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-S",
                "-B",
                "-c",
                _RUN_READER,
                str(repo.resolve()),
                pin,
                cutoff,
            ],
            cwd=directory,
            env=_git_env(),
            capture_output=True,
            check=True,
        )
    snapshot, validation = result.stdout.split(b"\n", 1)
    return snapshot + b"\n", validation


@contextmanager
def locked_channel(channel):
    if channel.is_symlink() or external_output_path(channel) != channel:
        raise ValueError("Invalid preview channel")
    channel.mkdir(parents=True, exist_ok=True, mode=0o700)
    # Lock the stable directory inode, not a pointer that will be replaced.
    fd = os.open(channel, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)

        def recheck():
            if not os.path.samestat(os.fstat(fd), channel.lstat()):
                raise ValueError("Preview channel changed")

        recheck()
        yield recheck
    finally:
        os.close(fd)
