"""Validate the proposal against a checked-out planning tree. Does not modify it."""
from pathlib import Path
from graphlib import TopologicalSorter
import re, json, sys
root=Path(sys.argv[1])/'.aitm/stories'
epic=root/'014/1402'
def field(header,name,default='[]'):
    m=re.search('^'+name+': (.*)$',header,re.M)
    return json.loads(m[1] if m else default)
records={}
for path in root.glob('*/*/story.md'):
    header=path.read_text().split('---',2)[1]
    records[int(path.parent.name)]=header
children=field(records[1402],'children')
deps=field(records[1402],'blocked-by')
assert len(children)==9 and len(deps)==7
assert all(field(records[n],'state')=='done' for n in children+deps)
assert max(field(records[n],'rank') for n in children)==90
graph={};hours={};names={}
for line in (epic/'plan/coverage.md').read_text().splitlines():
    if not re.match(r'^\| [A-Z]+[0-9]+ ',line): continue
    key,after,effort,scope=map(str.strip,line.strip('|').split('|'))
    assert key not in graph and scope and 0<float(effort)<=4
    hours[key]=float(effort)
    upstream=re.findall(r'[A-Z]+[0-9]+|#\d+',after)
    for dep in upstream:
        if dep.startswith('#'):assert int(dep[1:]) in deps
    graph[key]=set(x for x in upstream if not x.startswith('#'))
    names[key]=scope.split('.')[0]
order=list(TopologicalSorter(graph).static_order())
assert set(order)==set(hours)
ends=set(graph)-set().union(*graph.values())
assert ends=={'C1'}
assert all(key in graph for key in ('H1','R1','C1'))
print('Existing Done children',len(children),'Done prerequisites',len(deps))
print('Proposed children',len(order),'estimated hours',sum(hours.values()))
print('Acyclic order',*order)
print('Sole final child',*ends)
print('Only the proposed internal graph and named existing prerequisites were checked. Real subjects, permissions, implementation feasibility and hosted readback remain unverified.')
design=(epic/'design/coverage.md').read_text()
def inventory(text):
    return [tuple(map(str.strip,s.strip('|').split('|')[:3])) for s in text.splitlines() if re.match(r'^\| [A-Z]+[0-9]+ ',s)]
assert inventory(design)==inventory((epic/'plan/coverage.md').read_text())
assert len(hours)==18 and sum(hours.values())==60
assert set(graph['E1'])==set(graph['H5'])=={'H4'} and set(graph['H9'])=={'E1','H8'}
assert all(x not in graph['E1'] for x in ('H5','H6','H7','H8'))
assert set(map(int,re.findall(r'#(\d+)',inventory(design)[0][1])))==set(deps)
print('Same keys, order, completion edges and estimates in design and plan. H1 names all seven delivered prerequisites.')
print('Abort does not require H8 completion. The E1 active interval is an additional operational condition.')
