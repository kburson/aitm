set -euo pipefail
audit=$(cd "$(dirname "$0")" && pwd)
export UV_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
T=$(mktemp -d)
mkdir "$T/src" "$T/dist" "$T/old"
git archive HEAD packages |tar xf - -C "$T/src"
git archive a7d9041914111f41318892b05c3bace4f34d88f1 packages/aitm-github |tar xf - -C "$T/old"
cd "$T/src"
(cd packages/aitm-viewer/web; npm ci --offline --ignore-scripts --no-audit --no-fund; npm run build)
for p in core github usage agent-cost tia viewer history; do uv build --offline --wheel --no-sources --out-dir "$T/dist" packages/aitm-$p;done
uv build --offline --wheel --no-sources --out-dir "$T/dist" "$T/old/packages/aitm-github"
cd "$T/dist"
shasum -a 256 *.whl
for t in modern history;do
 uv venv --python 3.13.9 "$T/$t"
 py="$T/$t/bin/python"
 if test "$t" = modern;then
 uv pip install --python "$py" -r "$audit/versions.txt" aitm_core* aitm_github-0.2* aitm_usage* aitm_agent_cost* aitm_tia* aitm_viewer*
 else
 uv pip install --python "$py" -r "$audit/versions.txt" aitm_core* aitm_github-0.1* aitm_history*
 fi
 "$py" -IB - <<'PY'
import importlib,importlib.metadata as m,zipfile,sysconfig
from pathlib import Path
for p in sorted(d.name for d in m.distributions() if d.name.startswith('aitm-')):
 d=m.distribution(p)
 pkg=p.replace('-','_')
 importlib.import_module(pkg)
 for e in d.entry_points:assert callable(e.load())
 with zipfile.ZipFile(next(Path('.').glob(pkg+'-'+d.version+'-*.whl'))) as z:
    files=[n for n in z.namelist() if not n.endswith('/') and '.dist-info/' not in n]
    assert all(z.read(n)==(Path(sysconfig.get_path('purelib'))/n).read_bytes() for n in files)
    print('verified',p,d.version,len(files),len(d.entry_points))
PY
done
