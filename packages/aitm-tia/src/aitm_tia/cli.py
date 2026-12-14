"""Print an advisory decision without running tests."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .selection import select


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args(argv)
    try:
        data = args.evidence.read_bytes()
    except OSError:
        parser.error("Evidence unavailable. Run the baseline suite.")
    print(json.dumps(asdict(select(data, args.sha256)), sort_keys=True))
