"""Fixed synthetic command for the real Linux containment witness."""

import errno
import os
import socket
import subprocess
import sys
from pathlib import Path

NAMESPACES = ("user", "mnt", "net", "pid")


def observe():
    mode, runtime, outside, scratch, port, *identities = sys.argv[1:]
    root = Path(scratch)
    inside = tuple(os.readlink(f"/proc/self/ns/{name}") for name in NAMESPACES)
    assert all(a != b for a, b in zip(inside, identities[:4], strict=True))
    if mode == "descendant":
        assert inside == tuple(identities[4:])
    else:
        assert mode == "child"
    assert Path.cwd() == Path(__file__).parent
    assert Path(sys.prefix) == Path(runtime)
    assert Path(os.environ["HOME"]) == Path(os.environ["TMPDIR"]) == root

    marker = Path(runtime) / "runtime.txt"
    assert marker.read_bytes() == b"prepared runtime"
    assert not Path(outside).exists()
    for path in (Path(__file__), marker):
        try:
            with path.open("ab"):
                pass
        except OSError as error:
            assert error.errno == errno.EROFS, error
        else:
            raise AssertionError("source or runtime is writable")
    with socket.socket() as client:
        client.settimeout(2)
        assert client.connect_ex(("127.0.0.1", int(port))) != 0

    status = dict(
        line.split(":", 1)
        for line in Path("/proc/self/status").read_text().splitlines()
    )
    assert int(status["CapEff"], 16) == int(status["CapPrm"], 16) == 0
    (root / mode).write_text("confined")
    if mode == "child":
        for denied in (
            ("/usr/bin/mount", "-o", "remount,rw", str(Path.cwd())),
            ("/usr/bin/unshare", "--user", "--map-root-user", "--", "/usr/bin/true"),
        ):
            assert (
                subprocess.run(
                    denied, capture_output=True, check=False, timeout=3
                ).returncode
                != 0
            )
        subprocess.run(
            (sys.executable, "-B", __file__, "descendant", *sys.argv[2:], *inside),
            check=True,
            timeout=5,
        )
        print("contained child and descendant")


if __name__ == "__main__":
    observe()
