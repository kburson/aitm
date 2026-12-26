import os,json,hashlib,collections,subprocess
from pathlib import Path
from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0
d=Path.cwd();os.chdir('A')
pin=os.environ['pin'];i=inventory_v0(pin);m=map_v0(i)
heads={v.story:v.fields for v in i.headers};live=json.loads((d/'remote.graph').read_text())
mapped=json.loads((d/'links.json').read_text())
assert set(mapped)==set(live)==set(map(str,heads))
for k,v in mapped.items():
 assert v['parent']==live[k]['parent']==heads[int(k)].get('parent') and v['children']==sorted(heads[int(k)].get('children') or [])
assert all(v['children']==sorted(int(j) for j,b in mapped.items() if b['parent']==int(k)) for k,v in mapped.items())
def edges(g):return {(int(k),n) for k,r in g.items() for n in r['blocked_by']}
live_edges=edges(live);mapped_edges=edges(mapped)
header={(k,p) for k,v in heads.items() for p in v.get('blocked-by',[]) or []}
reverse={(c,k) for k,v in heads.items() for c in v.get('blocking',[]) or []}
assert mapped_edges=={(n,int(k)) for k,v in mapped.items() for n in v['blocking']}
assert mapped_edges==header and (129,135) not in mapped_edges and (129,300) in mapped_edges
assert not live_edges-mapped_edges
assert len(mapped_edges-live_edges)==44
assert all(heads[c]['state']=='done' for c,p in mapped_edges-live_edges)
print('GitHub',len(live_edges),'headers',len(header),'mapped',len(mapped_edges),'extra by closed story',collections.Counter(c for c,p in mapped_edges-live_edges))
print('reverse only',sorted(reverse-mapped_edges),'missing reverse headers',len(mapped_edges-reverse))
lines=['story,prerequisite,hosted,forward_header,reverse_header,mapped,forward_source,reverse_source']
by={(x.story,x.prerequisite):x for x in m.dependencies}
for pair in sorted(mapped_edges|header|reverse|live_edges):
 x=by.get(pair)
 def source(o):return o.path+'@'+str(o.line)
 fields=[*pair,*[int(pair in g) for g in (live_edges,header,reverse,mapped_edges)],source(x.forward) if x else '',source(x.reverse) if x else '']
 lines.append(','.join(map(str,fields)))
(d/'edges.csv').write_text('\n'.join(lines)+'\n')
