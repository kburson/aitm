set -eu
cd "$D"
head=de361838e013d515e5b03465ed770abb936ccf3c
git -C "$T" archive "$head" | tar xf - -C src
uvsafe(){ env -i PATH=/usr/bin:/bin HOME="$D/home" TMPDIR="$D/tmp" UV_CACHE_DIR="$(uv cache dir)" sandbox-exec -p '(version 1)(allow default)(deny network*)' "$(which uv)" "$@" ; }
(cd src; uvsafe build --offline --python "$B/python" --package aitm-core --wheel -o "$D/wheels"
uvsafe build --offline --python "$B/python" --wheel --no-sources packages/aitm-github -o "$D/wheels")
(cd wheels; shasum -a 256 -c ../lab/m1/wheels.txt)
uvsafe venv --offline --python "$B/python" "$D/install"
tail -n +3 lab/m1/packages.txt > deps
uvsafe pip install --offline --link-mode copy --python "$D/install/bin/python" wheels/*.whl -r deps
uvsafe pip check --offline --python "$D/install/bin/python"
sed -e "s/d948ddf54473c4339650adbe1e22c1791306191a/$head/" -e 's/a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa/54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d/' src/tools/qualification/adoption_launcher.py > lab/m1/qualify.py
