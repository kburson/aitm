"""File-backed CI adapter stand-in with explicit run ID and pending/completed states."""
from pathlib import Path
import subprocess
import sys

def launch(root, record):
    status = root / "run1144.status"
    status.write_text("pending\n")
    worker = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), str(status)])
    assert status.read_text().strip() == "pending"
    record(direction="fixture_ci", run="run1144", status="pending", candidate="candidate1144")
    return worker

if __name__ == "__main__":
    import time
    time.sleep(0.4)
    Path(sys.argv[1]).write_text("success\n")
