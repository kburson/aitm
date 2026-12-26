from pathlib import Path
import hashlib,json,subprocess,sys,re
p=Path(sys.argv[1])
ref="1bfde832b47894f639cf6c66e4a6633bc6df4131"
def git(*args):return subprocess.check_output(['git','-C',p,*args])
assert git('rev-parse','HEAD').decode().strip()==ref and not git('status','--porcelain')
raw=git('show',ref+':.aitm/board/blocked-by.json')
graph=json.loads(raw)['blocked_by']
numbers=set(map(int,graph))
edges={(int(k),i) for k,v in graph.items() for i in v}
for f in (p/'.aitm/stories').glob('*/*/story.md'):
 n=int(f.parent.name);numbers.add(n)
 for k,v in re.findall(r'^(parent|children|blocked-by|blocking): (.+)$',f.read_text().split('---\n',2)[1],re.M):
  if k=='parent' and v.isnumeric():edges.add((n,int(v)))
  if v.startswith('['):edges.update((n,i) for i in json.loads(v))
assert {1402,1455,1457,1260}<=numbers
wave={1402,1455,1456,1457,1458,1459,1460,1260}
while True:
 new=wave|{int(a) for a,b in edges if b in wave}
 if new==wave:break
 wave=new
pair={900001,900002}
assert not pair.intersection(numbers|wave) and not any(pair.intersection(e) for e in edges)
assert not any('Review Blocked-By changes for one issue' in f.read_text().split('---\n',2)[1] for f in (p/'.aitm/stories').glob('*/*/story.md'))
print('planning',ref,'board sha256',hashlib.sha256(raw).hexdigest(),'records',len(numbers),'relations',len(edges),'pair overlap 0')
print('New simulated epic 900001. One required entry first, story 900002 reserved in simulator only. No dependencies, other descendants, or historical links. Parent closure requires this one leaf.')
