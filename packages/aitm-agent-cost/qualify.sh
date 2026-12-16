#!/usr/bin/env bash
# Run from the source root with a clean #72 export and an empty scratch directory.
set -euo pipefail
core=${1:?private Core checkout}
out=${2:?absolute scratch directory}
python="$out/venv/bin/python"
echo "Candidate commit and tree"
git rev-parse HEAD 'HEAD^{tree}'
echo "Private Core commit and tree"
core_pin=$(git -C "$core" rev-parse HEAD 'HEAD^{tree}')
echo "$core_pin"
test "$core_pin" = "ad86ece8ca4d7158a35603cf4da48c64007eaecb
dd806e33ff4ecf0d81ee6c017eadf8b9ca87165f"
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
"$python" - "$core" <<'PYTHON'
import sys
from pathlib import Path
import aitm_agent_cost
import aitm_core
import aitm_usage
from tests.unit import test_c44

for package in (aitm_agent_cost, aitm_core, aitm_usage):
    path = Path(package.__file__).resolve()
    print(path)
    assert path.is_relative_to(Path(sys.prefix).resolve() / "lib")
assert Path(test_c44.__file__).resolve() == (
    Path(sys.argv[1]).resolve() / "packages/aitm-core/tests/unit/test_c44.py"
)
PYTHON
# Prove the optional v2 adapter fails closed on the unchanged legacy wheel.
"$python" -I - <<'PYTHON'
try:
    import aitm_agent_cost.metrics_prices
except RuntimeError as error:
    assert str(error) == "Agent Cost requires Core metrics v2 for pricing"
else:
    raise AssertionError("legacy Core unexpectedly admitted v2 pricing")
PYTHON

# Run each suite against its own Core version in a separate interpreter.
prices=packages/aitm-agent-cost/tests/test_metrics_prices.py
"$python" -m pytest -q packages/aitm-agent-cost/tests --ignore="$prices"
"$python" -m pytest -q packages/aitm-usage/tests/test_effort_core_export.py
"$python" -m pytest -q "$core/packages/aitm-core/tests/unit/test_c44.py"

# Only Core changes. Usage and Agent Cost must still come from installed wheels.
export PYTHONPATH="$PWD/packages/aitm-core/src"
"$python" - <<'PYTHON'
import sys
from pathlib import Path
import aitm_agent_cost.metrics_prices as pricing
import aitm_core.metrics.codec as codec
import aitm_usage.effort.metrics_invocations as usage

assert Path(codec.__file__).resolve() == Path("packages/aitm-core/src/aitm_core/metrics/codec.py").resolve()
for module in (pricing, usage):
    assert Path(module.__file__).resolve().is_relative_to(Path(sys.prefix).resolve() / "lib")
PYTHON
"$python" -m pytest -q "$prices"
