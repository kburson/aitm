"""Fixture check that only passes for the exact deliverable bytes."""

from hashlib import sha256
from pathlib import Path
from sys import argv


def main():
    artifact, expected_digest = argv[1:]
    observed_digest = sha256(Path(artifact).read_bytes()).hexdigest()
    print(observed_digest)
    if observed_digest != expected_digest:
        raise SystemExit(7)


if __name__ == "__main__":
    main()
