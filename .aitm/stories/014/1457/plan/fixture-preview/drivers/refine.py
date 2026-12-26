"""Operator composition of the installed low-level transport for two verify-only fields."""
import sys,os
from pathlib import Path
sys.path.append(str(Path(__file__).parent))
import project_operator as a
from snapshot import tip,life
from aitm_github.project import SET
from dataclasses import asdict
os.chdir(a.folder)
n=int(sys.argv[2]);key=sys.argv[3]
assert n in (900001,900002) and key in ('size','estimate')
t=tip(); row=life(t,n)
assert row.workflow_state.state_id=='review'
e=row.estimates['refine']
assert (e.size,e.agent_hours,e.basis)==('S',3.5,'clock')
route,board=a.initialize(n,'refine-'+t+'-'+key)
route.check()
f=a.d.binding(key)
tag=['refinement',n,a.item,f.id,t]
a.allowed_keys[route.claim_key(tag)]=key
def refresh():
 assert route.read(('refine',t,n))==[t,n,e.size,e.agent_hours,e.basis]
 assert board.state(a.item)[0]['state']=='OPEN'
 assert board.observe(a.item,'status').value==a.status['In review']
 return asdict(board.observe(a.item,key))
desired=e.size if key=='size' else e.agent_hours
payload=dict(singleSelectOptionId=dict(f.options)[desired]) if key=='size' else dict(number=desired)
body=dict(query=SET,variables=dict(project=a.d.project,item=a.item,field=f.id,value=payload))
prior=refresh()
print('signed',t,n,key,prior,flush=True)
if prior['value'] is None:
 assert prior['complete'] and sys.argv[4]=='write' and not route.operator.lookup(route.claim_key(tag))
 route._send(tag,prior,'POST','graphql',body,refresh,exclusive=True)
 raise AssertionError('expected interrupted dispatch')
assert prior['value']==desired and prior['complete'] and sys.argv[4]=='verify'
route.receipt(tag,'POST','graphql',body,[a.item,key,desired])
print('confirmed exact claim and unchanged',n,key,desired)
