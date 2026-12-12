from pathlib import Path
from runpy import run_path

checks = sorted(Path(__file__).parent.glob("*_checker.py"))
assert checks, "At least one independently delivered checker is required"
for check in checks:
    run_path(str(check), run_name="__main__")
