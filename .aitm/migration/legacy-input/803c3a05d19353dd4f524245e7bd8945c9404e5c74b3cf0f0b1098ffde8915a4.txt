#!/bin/bash
set -euo pipefail
scratch=$(mktemp -d)
echo "$scratch"
export UV_OFFLINE=1
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONDONTWRITEBYTECODE=1
uv venv --offline --python 3.13 "$scratch/venv"
uv pip install --offline --python "$scratch/venv/bin/python" ./packages/aitm-core ./packages/aitm-github
aitm="$scratch/venv/bin/aitm"
.venv/bin/python - "$scratch" <<'PY'
from pathlib import Path
from textwrap import dedent
import sys
s=Path('packages/aitm-core/tests/integration/test_c11.py').read_text()
Path(sys.argv[1],'review.toml').write_text(dedent(s.split('review.write_text(',1)[1].split('"""',2)[1].lstrip('\\\n')))
PY
cd "$scratch"
git init -q -b trunk fixture
cd fixture
git config user.email fixture@example.invalid
git config user.name Fixture
git commit -qm seed --allow-empty
probe() {
    local expected=$1 marker=$2 result=0 message
    message=$("$aitm" github doctor 2>&1) || result=$?
    printf '%s\nexit %s\n' "$message" "$result"
    test "$result" -eq "$expected"
    grep -Fq "$marker" <<< "$message"
}
probe 2 "No such command 'github'"
init=("$aitm" --json init --local --default-branch trunk --planning-branch planning --review-policy "$scratch/review.toml")
pending=0
"${init[@]}" || pending=$?
test "$pending" -eq 4
git add .aitm.toml aitm-workflow.toml .gitignore
git commit -qm bootstrap
"${init[@]}"
probe 5 "disabled by committed policy"
sed -i '' 's/enabled = \[\]/enabled = ["github"]/' .aitm.toml
git diff
git add .aitm.toml
git commit -qm "Enable GitHub extension only"
probe 0 'Host unbound. live qualification unknown. Verify retained receipts. governed writes disabled (#1176).'
