set -eu
umask 077
A=$D/lab/m3
V=$D/install
mkdir "$X" "$X/home" "$X/tmp" "$X/source"
cd "$X"
safe(){ env -i PATH="$V/bin:/usr/bin:/bin" HOME="$X/home" TMPDIR="$X/tmp" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file GIT_NO_LAZY_FETCH=1 GIT_TERMINAL_PROMPT=0 sandbox-exec -p '(version 1)(allow default)(deny network*)' "$@"; }
iso(){ safe "$V/bin/python" -IB "$@"; }
R=$F/qualified/pre/root
H=3e507f8bf7538b3b36c03f04513341c77f543fb7
L=5304e95b51a161a103947ea1e9456f2754accb1c
test "$(iso -c 'import json,sys; print(json.load(open(sys.argv[1]))["tip"])' "$S/../1437/plan/ledger.json")" = "$L"
cp "$F/records.bundle" "$R/ack-binding" "$R/ack-board.db" source/
chmod 400 source/*
shasum -a 256 source/*
test "$(safe git bundle list-heads source/records.bundle)" = "$L refs/heads/records"
for x in correct repair;do
 mkdir "$x"
 uuidgen > "$x/window"
 safe git init -q --bare "$x/git"
 safe git -C "$x/git" bundle verify "$X/source/records.bundle"
 safe git -C "$x/git" bundle unbundle "$X/source/records.bundle" >/dev/null
 safe git -C "$x/git" update-ref refs/heads/records "$L"
 safe git -C "$x/git" merge-base --is-ancestor "$H" "$L"
 safe git -C "$x/git" update-ref refs/heads/proof "$H"
 test -z "$(safe git -C "$x/git" remote)"
done
for phase in correct drift ambiguous missing competitor crash recover replay;do
 x=repair; if [ "$phase" = correct ];then x=correct;fi
 code=0
 time iso "$A/proof.py" "$D/src/packages/aitm-github/tests" "$X/source" "$X/$x" "$phase" || code=$?
 echo "$phase exit $code"
 if [ "$phase" = crash ];then test "$code" = 75;else test "$code" = 0;fi
 if [ "$phase" = crash ] || [ "$phase" = correct ] || [ "$phase" = recover ] || [ "$phase" = replay ];then
  iso "$A/audit.py" "$x" "$phase" "$H" "$L"
 fi
done
cmp source/records.bundle "$F/records.bundle"
cmp source/ack-binding "$R/ack-binding"
cmp source/ack-board.db "$R/ack-board.db"
echo "original inputs unchanged"
