set -eu
umask 077
A=$D/lab/m2
V=$D/install
mkdir "$X" "$X/home" "$X/tmp" "$X/private"
cd "$X"
safe(){ env -i PATH="$V/bin:/usr/bin:/bin" HOME="$X/home" TMPDIR="$X/tmp" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file GIT_NO_LAZY_FETCH=1 GIT_TERMINAL_PROMPT=0 sandbox-exec -p "(version 1)(allow default)(deny network*)$extra" "$@"; }
extra=''
iso(){ safe "$V/bin/python" -IB "$@"; }
G=$D/src/packages/aitm-github/tests
J=$X/fixture
iso "$A/setup.py" "$D/src/packages/aitm-core" "$J" > setup.log
echo "initial records $(safe git -C "$J/fixture-planning" rev-parse records)"
for phase in send hidden duplicate recover; do
 echo "$phase"
 time iso "$A/phase.py" "$G" "$J" "$phase"
done
iso "$A/replay.py" "$G" "$J" capture
for who in issuer writer; do
 safe ssh-keygen -q -t ed25519 -N '' -C offline -f "$J/$who"
done
echo "issuer $(cat "$J/issuer.pub")" > "$J/allowed"
iso "$A/replay.py" "$G" "$J" seed 2>sign.log
mv "$J"/{issuer,writer} "$X/private/"
chmod 400 "$J"/{board,receipt,issuer.sig,writer.sig,wrong,wrong.sig,allowed,server.db,binding}
extra="(deny file-read* (subpath \"$X/private\"))(deny file-write* (subpath \"$J/fixture-planning\") (literal \"$J/server.db\"))"
for phase in substituted stale missing incomplete writer self digest accepted recheck; do
 time iso "$A/replay.py" "$G" "$J" "$phase"
done
iso - "$J" <<'PY'
import sqlite3,sys,json
from pathlib import Path
j=Path(sys.argv[1])
db=sqlite3.connect((j/'server.db').as_uri()+'?mode=ro&immutable=1',uri=True)
assert [db.execute('select count(*) from '+t).fetchone()[0] for t in ('claims','requests','issues')]==[1,1,1]
s,h,d,r=[json.loads((j/(p+'.json')).read_bytes()) for p in ('send','hidden','duplicate','recover')]
assert s['after']==h['before']==h['after']==d['before']==d['after']==r['before']
for key in ('policy','approved_sha256','binding'):
 assert len({x[key] for x in (s,h,d,r)})==1 and r[key]
assert json.loads((j/'binding').read_bytes())['publication']==r['after']
print('one durable claim, one POST, one issue, zero resend, continuous records')
PY
