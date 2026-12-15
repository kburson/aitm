#!/usr/bin/env bash
# Run from the source root with a clean #72 export and an empty scratch directory.
set -euo pipefail
core=${1:?private Core checkout}
out=${2:?absolute scratch directory}
python="$out/venv/bin/python"
(
  cd "$core"
  uv build --offline --wheel --no-sources --out-dir "$out" packages/aitm-core
  uv export --locked --package aitm-core --no-emit-workspace --no-header --no-annotate \
    --output-file "$out/requirements.txt" >/dev/null
)
for package in aitm-usage aitm-agent-cost; do
  uv build --offline --wheel --no-sources --out-dir "$out" "packages/$package"
done
(
  cd "$out"
  shasum -a 256 -c <<'PINS'
83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df  aitm_core-0.1.0-py3-none-any.whl
0bd9a5299eb0f4f663b1178ed4f2bd79f6e9665bb6204ed47b1090c358c99ebd  requirements.txt
PINS
  shasum -a 256 *.whl
  uv venv --python 3.13.9 venv
  uv pip install --python "$python" --require-hashes -r requirements.txt
  uv pip install --python "$python" --no-deps aitm_core-*.whl
  uv pip check --python "$python"
  venv/bin/aitm --help >/dev/null
  "$python" -I -c 'from aitm_core.ext.discovery import installed_declarations as declarations; assert not declarations()'
  if uv pip install --python "$python" --offline --no-index aitm_agent_cost-*.whl >missing.log 2>&1; then
    exit 1
  fi
  grep 'aitm-usage' missing.log
  uv pip install --python "$python" --offline --no-index aitm_usage-*.whl
  venv/bin/aitm-effort --help >/dev/null
  "$python" -I -c 'from aitm_core.ext.discovery import installed_declarations as declarations; assert not declarations()'
  uv pip install --python "$python" --offline --no-index aitm_agent_cost-*.whl
  uv pip check --python "$python"
  uv pip install --python "$python" -c requirements.txt pytest==9.2.0 dulwich==0.25.2
)
export PYTHONPATH="$PWD/packages/aitm-usage/tests:$core/packages/aitm-core"
"$python" -m pytest -q packages/aitm-agent-cost/tests
"$python" -m pytest -q packages/aitm-usage/tests/test_effort_core_export.py
"$python" -m pytest -q "$core/packages/aitm-core/tests/unit/test_c44.py"
