set -eu
export UV_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
export RUNNER_TEMP=$(mktemp -d)
mkdir "$RUNNER_TEMP/old"
git archive ad86ece8ca4d7158a35603cf4da48c64007eaecb |tar xf - -C "$RUNNER_TEMP/old"
(
 cd "$RUNNER_TEMP/old"
 uv build --offline --wheel --no-sources --out-dir "$RUNNER_TEMP" packages/aitm-core
 uv export --locked --package aitm-core --no-emit-workspace --no-header --no-annotate --output-file "$RUNNER_TEMP/requirements.txt" >/dev/null
 cd "$RUNNER_TEMP"
 echo '83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df  aitm_core-0.1.0-py3-none-any.whl' | shasum -a 256 -c -
 echo '0bd9a5299eb0f4f663b1178ed4f2bd79f6e9665bb6204ed47b1090c358c99ebd  requirements.txt' | shasum -a 256 -c -
 uv venv --python 3.13.9 venv
 uv pip install --python venv/bin/python --require-hashes -r requirements.txt
 uv pip install --python venv/bin/python --no-deps aitm_core-*.whl
)
py="$RUNNER_TEMP/venv/bin/python"
"$py" -I -c 'from aitm_core.ext.discovery import installed_declarations; assert not installed_declarations()'
uv build --offline --wheel --no-sources --out-dir "$RUNNER_TEMP" packages/aitm-github
sha256sum "$RUNNER_TEMP"/aitm_github-*.whl
uv pip install --python "$py" --offline --no-index "$RUNNER_TEMP"/aitm_github-*.whl
uv pip check --python "$py"
metrics=packages/aitm-github/tests/test_metrics_projection.py
housekeeping=packages/aitm-github/tests/test_housekeeping.py
"$py" -m pytest -q packages/aitm-github/tests --ignore=packages/aitm-github/tests/test_local_inputs.py --ignore="$metrics" --ignore="$housekeeping" --ignore=packages/aitm-github/tests/test_project24.py --ignore=packages/aitm-github/tests/test_live_housekeeping.py --ignore=packages/aitm-github/tests/test_ordered.py
"$py" -I - <<'PYTHON'
from aitm_github.project import metrics_preview
try:
    metrics_preview(None, None, None)
except RuntimeError as exc:
    assert str(exc) == "Metrics projection requires Core metrics v2"
else:
    raise AssertionError("legacy Core unexpectedly admitted v2")
PYTHON
export PYTHONPATH="$PWD/packages/aitm-core/src"
"$RUNNER_TEMP/venv/bin/python" -m pytest -q packages/aitm-github/tests/test_local_inputs.py packages/aitm-github/tests/test_metrics_projection.py packages/aitm-github/tests/test_housekeeping.py packages/aitm-github/tests/test_project24.py packages/aitm-github/tests/test_live_housekeeping.py packages/aitm-github/tests/test_ordered.py
