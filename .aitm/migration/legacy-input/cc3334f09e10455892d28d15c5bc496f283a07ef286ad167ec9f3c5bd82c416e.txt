import os,sys,sqlite3,hashlib,json
from pathlib import Path
sys.path.append(str(Path(__file__).parent))
from snapshot import git,life,tip,blob,snapshot
os.chdir(sys.argv[1])
db=sqlite3.connect('file:provider.db?mode=ro',uri=True)
head=tip()
print('snapshot',snapshot(db))
start='f584ac7648273d4957065697fc459b70c74a8b92'
commits=git('rev-list','--reverse',start+'..'+head).decode().splitlines()
assert git('rev-parse',commits[0]+'^').decode().strip()==start
for x in commits:
 diff=git('diff-tree','--no-commit-id','-r','--name-only',x).decode().splitlines()
 print('published',x,','.join(p.split('/')[-1] for p in diff))
for n in [900001,900002]:
 p=f'.aitm/stories/9000/{n}/events.jsonl'
 begin=blob(start,p);end=blob(head,p)
 assert end.startswith(begin)
 for l in end[len(begin):].splitlines():
  row=json.loads(l);d=row['data']
  if row['type']=='core.state.changed':print(n,'transition',d['from']['state_id'],d['to']['state_id'],d['mode'])
  elif row['type']=='core.guard.evaluated':print(n,row['type'],d.get('guard'),d.get('ok'),d.get('code'))
  else:print(n,row['type'])
 a=life(head,n)
 for role,x in a.accepted_documents.items():print(n,role,hashlib.sha256(blob(head,x.path)).hexdigest(),x.canonical_digest)
for row in db.execute('select effects.rowid,operation,actor,request,observed from claims join effects using(id) where effects.rowid>12 order by effects.rowid'):
 assert row[1].removeprefix('stage-') in commits and row[2]==802
 print(*row)
assert head==tip()
