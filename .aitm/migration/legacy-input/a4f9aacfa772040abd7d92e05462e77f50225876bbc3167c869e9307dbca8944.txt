from pathlib import Path
import json,sqlite3,hashlib,sys,subprocess
root=Path(sys.argv[1])
def result(part):
 return next(json.loads(line) for line in Path(str(root)+'-'+part+'.txt').read_text().splitlines() if line.startswith('{'))
i,r,a=(result(k) for k in ('issue','resume','ack'))
assert i['issue'] is None and i['publication']=='pending'
assert i['operation_id']==r['operation_id']==a['operation_id']
assert r['issue']==a['issue']==900001 and r['publication']==a['publication']=='verified' and r['pending'] and not a['pending']
assert Path(str(root)+'-ack.txt').read_text().endswith('exit 0 unchanged True\n')
def git(*args):
 return subprocess.check_output(['git','-C',root/'fixture-planning',*args]).decode().strip()
tip=git('rev-parse','records')
assert tip==Path(str(root)+'-resume.txt').read_text().split()[-1]
paths=git("ls-tree","-r","--name-only","records").splitlines()
for suffix in ['claim-1.json','reservation.json','issue.json','graduated.json']:
 assert len([p for p in paths if p.startswith('.aitm/identity/') and p.endswith('/'+suffix)])==1
db=sqlite3.connect("file:"+str(root/'journal')+"?mode=ro",uri=True)
rows=[json.loads(r[0]) for r in db.execute('select record from claims')]
assert len(rows)==3 and len(set(row["effect"]["key"] for row in rows))==3
assert db.execute("select count(*) from bindings").fetchone()==(1,)
for name in ("request","member.sha","status.sha"):
 body=(root/name).read_text().strip().strip('"')
 assert sum(row["effect"]["request"]==body for row in rows)==1
print('Verified 1 issue, 1 binding, 3 unique claims matching 3 simulated sends, no resend.')
print('Signed observation artifacts retained privately:',db.execute('select count(*) from evidence').fetchone()[0])
print('Planning publication and unchanged final tip',tip)
print('Final acknowledgement',a['publication'],'pending',a['pending'])
