set -eu
umask 077
A=$D/lab/m1
HIST=1ceffa1bd4215a40455e4c72bb43c75fa1520b32
NOW=51fd0cc3377778235f019bd168a7033289de3f75
V=$D/install
mkdir "$X" "$X/home" "$X/tmp"
cd "$X"
safe(){ env -i PATH=/usr/bin:/bin HOME="$X/home" TMPDIR="$X/tmp" GIT_OPTIONAL_LOCKS=0 GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file GIT_NO_LAZY_FETCH=1 GIT_TERMINAL_PROMPT=0 sandbox-exec -p "(version 1)(allow default)(deny network*)$extra" "$@"; }
extra=''
iso(){ safe "$V/bin/python" -IB "$@"; }
qual(){ safe "$B/python" -I -S -B -X pycache_prefix=/dev/null "$A/qualify.py" "$1" "$D/wheels"; }
safe git init -q -b planning
safe git bundle unbundle "$D/inputs.bundle" >/dev/null
safe git bundle unbundle "$D/trunk.bundle" >/dev/null
safe git update-ref refs/heads/trunk de361838e013d515e5b03465ed770abb936ccf3c
safe git update-ref refs/heads/planning "$NOW"
test -z "$(safe git remote)"
extra='(deny file-write*)(allow file-write* (literal "/dev/null"))'
before=$(safe git show-ref)
echo "$before"
code=0
qual "$STALE" > stale.out 2> stale.err || code=$?
cat stale.err
test "$code" = 1 && test ! -s stale.out || exit 9
grep -q '"mismatch": "payload inventory"' stale.err
echo "stale exit $code empty stdout"
qual "$V"
for tip in "$HIST" "$NOW"; do
 for n in 1 2; do
  iso "$V/bin/aitm" --json migrate v0 --dry-run --tip "$tip" --planning-branch planning --default-branch trunk > "$tip.$n"
 done
 cmp "$tip.1" "$tip.2"
 shasum -a 256 "$tip.1" "$tip.2"
done
iso "$A/check.py" "$HIST" "$NOW" "$D"
test "$before" = "$(safe git show-ref)"
echo "refs unchanged"
