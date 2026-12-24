"""Validate the evidence from the pinned product root. Do not run under -O."""
from collections import Counter
from pathlib import Path
import csv,hashlib,subprocess
root=Path(__file__).resolve().parent
def load(name):
    with (root/(name+'.csv')).open() as stream:
        yield from csv.DictReader(stream)
def git(*args):return subprocess.check_output(['git',*args]).decode().strip()
assert git('rev-parse','HEAD')=='6fb3d9018b1bfb27c32b715683b2fd0d11de1340'
assert not git('status','--short')
names=git('ls-files','-z').rstrip('\0').split('\0')
assert len(names)==len(set(names))==1358
inv=list(load('inventory'))
assert [r['path'] for r in inv]==names
for row in inv:
    b=Path(row['path']).read_bytes()
    assert hashlib.sha256(b).hexdigest()==row['sha256'] and len(b)==int(row['bytes'])
    assert row['depth']=='AST + references' or row['restriction']
ds=list(load('dispositions'))
assert len(ds)==len({(r['path'],r['symbol']) for r in ds})==1369
assert sorted(r['path'] for r in ds if r['symbol']=='*')==sorted(names)
assert all(r['path'] in names and all(r.values()) for r in ds)
assert Counter(r['trace'][:2] for r in ds if r['symbol']!='*')=={'C1':3,'C2':4,'C3':2,'C4':2}
edges=list(load('callers'))
paths=set(names)
assert len(edges)==len({tuple(r.values()) for r in edges})==60889
assert all(r['caller'] in paths and r['revision']=='6fb3d9018b1b' and (r['callee'] in paths or r['confidence']=='external-or-unresolved') for r in edges)
for a,b,i,t in [('adoption.py','pickup.py',95,'project as pickup'),('adoption.py','__init__.py',11,'_session as _bound'),('test_broker.py','broker.py',56,'Fixture'),('verification/lanes.py','containment_linux.py',108,'adapter'),('aitm-github/README.md','ordered.py',151,'aitm_github.ordered.OrderedBinding')]:
    assert any(r['caller'].endswith(a) and r['callee'].endswith(b) and int(r['line'])==i and r['symbol']==t for r in edges)
for b in ('broker','housekeeping'):
    assert {r['caller'] for r in edges if r['callee'].endswith('aitm_github/'+b+'.py')}=={'packages/aitm-github/tests/test_'+b+'.py'}
print(len(names),len(ds),len(edges),Counter(r['confidence'] for r in edges))
assert len(list(load('duplicates')))==4
obs=list(load('observations'))
assert any(r['module']=='aitm_core.cli.app' and r['code_name']=='main' and r['processes']=='34' for r in obs)
assert {r['trace']:(r['calls'],r['effects']) for r in obs if r['calls']}=={'deny':('0','0'),'allow':('2','1')}
assert all((root/name).is_file() for name in ['README.md','authority.md','overlap.md','candidates.md','imports.txt','authority-checks.txt','wheels.txt'])
print('Verified inventory, primary rows, eleven overrides, five hand samples, C4 inbound set and observation controls')
