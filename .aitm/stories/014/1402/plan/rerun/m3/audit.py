import sys,sqlite3,json,subprocess,hashlib
from pathlib import Path
x,phase,h,l=sys.argv[1:]
def git(*args):return subprocess.check_output(['git','-C',x+'/git',*args]).strip()
def sha(b):return hashlib.sha256(b).hexdigest()
db=sqlite3.connect((Path(x)/'server.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
claims=db.execute('select * from claims').fetchall()
sends=db.execute('select * from sends').fetchall()
cell,=db.execute('select option,name,version from cell').fetchall()
assert len(claims)==len(sends)==int(x=='repair')
assert cell==('backlog','Backlog','2026-12-25T08:00:0'+str(len(sends))+'Z')
assert git('rev-parse','records').decode()==l
tip=git('rev-parse','proof').decode()
evidence=None
if phase=='crash':assert tip==h
else:
 assert git('rev-parse','proof^').decode()==h
 path='.aitm/stories/000/2/evidence/housekeeping/status-repair.json'
 assert git('diff','--name-only',h,tip).decode()==path
 evidence=sha(subprocess.check_output(['git','-C',x+'/git','show','proof:'+path]))
if sends:
 payload=json.loads(sends[0][0])
 assert payload['variables']==dict(project='project',item='I2',field='Status-id',value=dict(singleSelectOptionId='backlog'))
print(json.dumps(dict(audit=phase,tip=tip,cell=cell,claims=claims,sends=len(sends),evidence=evidence)))
