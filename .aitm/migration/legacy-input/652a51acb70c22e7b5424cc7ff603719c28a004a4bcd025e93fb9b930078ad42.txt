"""All candidate edits confined to this synthetic checkout."""
from pathlib import Path
import shutil,sys,subprocess,os,hashlib,json
l=Path(sys.argv[1])
os.chdir(l/'root')
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
assert git('rev-parse','fixture-900002')==git('rev-parse','trunk')=='8620726aa297177c963ebdc5da6d9f9e75466b2d'
assert not git('status','--porcelain')
for r in ['fixture-remote','fixture-planning']:assert git('remote','get-url',r)==str(l/r)
assert git('rev-parse','records')==git('ls-remote','fixture-planning','refs/heads/records').split()[0]
git('switch','-q','fixture-900002')
staging=l/'stage'
files=[str(p.relative_to(staging)) for p in staging.rglob('*') if p.is_file()]
assert len(files)==11 and all(p.endswith(('.py','.toml','.lock')) for p in files),files
for p in files:
 path=Path(p)
 assert not path.exists()
 path.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(staging/path,path)
git('add','--',*files)
git('diff','--check','--cached')
git('commit','-qm','[#900002] Preview Blocked-By changes with isolated checks in the fixture')
assert not git('status','--porcelain')
print(git('show','-s','--format=%H %T %P'))
