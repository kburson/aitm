# Independent reducer checks

Run with the reviewed checkout and Core source on PYTHONPATH. For replay pass packages/aitm-core/tests/fixtures/legacy-shared-v1.json as the first argument and include the checkout root on PYTHONPATH.

## timeline

~~~python
"""Independent discrete-time comparison for #1201. Run in the Core source checkout."""
import random
from aitm_core.metrics.contract import Scope, Fact, Contribution, VERSION, Report
from aitm_core.metrics.codec import TrustedPin,encode,decode
from aitm_core.metrics.reduce import reduce_scope
import json
randomizer=random.Random(1199)
pin='a'*64
scope=Scope(project='project',root=1,story=1,tree=pin)
base=dict(scope=scope,cycle='first',attempt='a',plan=pin,source=pin)
count=conflict=0
for i in range(1000):
 W=set(range(20))
 edges=[(0,'pickup','start'),(20,'notification','deliver'),(20,'channel_ack','deliver')]
 sets={}
 for kind in ('backlog','ready','owner_block','ci','tool','review','validation'):
  sets[kind]=set()
  for j in range(randomizer.randrange(3)):
   a,b=sorted(randomizer.sample(range(21),2))
   sets[kind].update(range(a,b))
   edges.extend([(a,kind+'_start',kind+str(j)),(b,kind+'_end',kind+str(j))])
 events=[]
 for j,(t,k,op) in enumerate(sorted(edges,key=lambda x:(x[0],{'pickup':0,'notification':2,'channel_ack':3}.get(x[1],1))),1):
  events.append(Fact(**base,producer='host',sequence=j,previous=None,event='e'+str(j),occurrence='f'+str(j),payload=pin,kind=k,at_ms=t,clock='utc',precision='ms',operation=op,causes=(events[-1].event,) if k=='channel_ack' else ()))
 actors={};rows=[]
 for j in range(randomizer.randrange(1,8)):
  a,b=sorted(randomizer.sample(range(21),2))
  who='worker'+str(randomizer.randrange(3))
  actors.setdefault(who,set()).update(range(a,b))
  rows.append(Contribution(**base,actor=who,start_ms=a,end_ms=b,occurrence='r'+str(j),kind='engagement'))
 P=sets['backlog']|sets['ready']
 E=set.union(*actors.values())
 F=E|sets['ci']|sets['tool']|sets['validation']|sets['review']
 U=sets['owner_block']-F-P
 r=reduce_scope(scope,events,rows)
 if P&F:
  assert r.actual_ms is None
  conflict+=1
 else:
  assert r.actual_ms==len(W-P-U),(i,r.actual_ms,len(W-P-U))
  count+=1
 assert r.effort_ms==sum(map(len,actors.values())),i
 assert r.get('engaged_wall').verified==len(E)
 assert r.get('overlap').verified==r.effort_ms-len(E)
 report=Report(version=VERSION,scope=scope,plan=pin,manifest=pin,calculation='v2',cycles=r.cycles,cutoff_ms=r.cutoff_ms,measures=r.measures)
 raw=encode(report)
 assert decode(raw,TrustedPin(project='project',root=1,story=1,tree=pin,version=VERSION,digest=json.loads(raw)['digest']))==report
print('fully balanced',count,'conflicts held',conflict)
~~~

## replay

~~~python
from tools.story_dashboard.delivery import CloseKey,VerifiedCycle,project_delivery
import json,sys
children=[VerifiedCycle(CloseKey('p',n,f'close-{n}'),f'cycle-{n}',pickup=0,done=4330000) for n in range(2,8)]
epic=VerifiedCycle(CloseKey('p',1,'close-1'),'cycle-1',pickup=0,done=4330000,children=tuple(x.key for x in children))
raw=project_delivery({x.key:(x,) for x in [*children, epic]},{1:epic.key})[1].wire()
assert json.loads(json.dumps(raw))==json.load(open(sys.argv[1]))
print(raw['actual_ms'],raw['calendar_ms'])
~~~
