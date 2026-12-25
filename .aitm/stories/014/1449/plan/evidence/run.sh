set -eu
for x in repair correct;do
 mkdir "$D/$x"
 git init -q --bare "$D/$x/git"
 git -C "$D/$x/git" bundle unbundle "$F/records.bundle" >/dev/null
 git -C "$D/$x/git" update-ref refs/heads/records 5304e95b51a161a103947ea1e9456f2754accb1c
 git -C "$D/$x/git" update-ref refs/heads/proof "$H"
done
for i in correct drift ambiguous missing competitor crash recover replay;do
 x=repair; if [ "$i" = correct ];then x=correct;fi
 code=0
 iso "$D/proof.py" "$W/packages/aitm-github/tests" "$R" "$D/$x" "$i" > "$D/$i.out" || code=$?
 cat "$D/$i.out"
 if [ "$i" = crash ];then test "$code" = 75;else test "$code" = 0;fi
done
