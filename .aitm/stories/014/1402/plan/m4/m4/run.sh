set -eu
umask 077
cd "$D"
cmp "$S/plan/rerun/m1/qualify.py" "$O/lab/m1/qualify.py"
(cd "$O/wheels"; shasum -a 256 -c "$S/plan/rerun/m1/wheels.txt")
sed -e 's/d948ddf54473c4339650adbe1e22c1791306191a/de361838e013d515e5b03465ed770abb936ccf3c/' -e 's/a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa/54aa10179b4e54b2f94d8f28f56df707f5a1f0b3bf756d5fbcdd4ef83b693f7d/' src/tools/qualification/adoption_launcher.py |cmp - "$O/lab/m1/qualify.py"
shasum -a 256 pilot_operator.py src/packages/aitm-github/tests/{test_issuance,test_host,test_backlog}.py
export STALE=$(dirname "$(dirname "$(realpath "$(which aitm)")")")
for trial in a b; do
 date -u +%FT%TZ
 export X=$D/$trial
 time D="$O" bash "$D/probe/select.sh"
 (cd "$X"; time env -i HOME="$X/home" TMPDIR="$X/tmp" PATH=/usr/bin:/bin GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file GIT_TERMINAL_PROMPT=0 sandbox-exec -p '(version 1)(allow default)(deny network*)' "$O/install/bin/python" -IB "$D/probe/check.py" "$D" "$O")
 date -u +%FT%TZ
done
