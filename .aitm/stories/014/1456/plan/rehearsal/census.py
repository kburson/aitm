import os,json,subprocess,hashlib,zipfile,sysconfig,rfc8785,collections,sys
from pathlib import Path
from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0,entry_reserved
d=Path(os.environ['D']);o=Path(os.environ['O']);pin=os.environ['pin']
h=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args])
def read(path):return git('show',pin+':'+path)
print(sys.version,h((o/'install/bin/aitm').read_bytes()))
for w in sorted((o/'wheels').glob('*.whl')):
 p=w.name.split('-')[0]
 with zipfile.ZipFile(w) as z:
  names=[n for n in z.namelist() if n.startswith(p+'/') and not n.endswith('/')]
  assert names and all(Path('packages',p.replace('_','-'),'src',n).read_bytes()==z.read(n)==(Path(sysconfig.get_path('purelib'))/n).read_bytes() for n in names)
  print(p,len(names),h(w.read_bytes()))
assert git('status','--porcelain')==b''
i=inventory_v0(pin);m=map_v0(i);heads={a.story:a for a in i.headers}
assert len(heads)==len(m.stories)
def key(e):return e.origin.path,e.origin.line,e.origin.raw_digest
allrows=m.events+m.opaque
assert len(i.records)==len(set(map(key,allrows)))==len(allrows) and set(map(key,allrows))==set(map(key,i.records))
assert [e.story for e in m.opaque]==[1158]*3
rows=collections.defaultdict(list);links={};kinds={}
for e in m.events: rows[e.story].append(e)
keys=[]
for b in m.blockers:
 assert b.affected_operation=='issuance'
 e,=[e for e in rows[b.story] if key(e)[:2]==(b.path,b.line)]
 k=e.data['plan_key'];assert k and entry_reserved(m,1456,k);keys.append((*key(e),k))
assert len(keys)==52 and h(repr(sorted(keys)).encode())=='58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd'
(d/'keys.json').write_text(json.dumps([x[-1] for x in keys]))
print(len(i.records),len(m.events),len(m.opaque),len(keys),h(repr(sorted(keys)).encode()))
r=next(x for x in i.records if x.file_story==1402 and x.origin.line==16)
bad=r.model_copy(update={'envelope':dict(r.envelope,type='core.unrecognized.required')})
mutant=i.model_copy(update={'records':tuple(bad if x is r else x for x in i.records)})
stop,=[b for b in map_v0(mutant).blockers if b.affected_operation=='cutover']
assert (stop.path,stop.line,stop.code)==(r.origin.path,16,'unsupported-required-legacy-event')
print(stop.code,stop.path,stop.line)
for s in m.stories:
 n=s.story;kinds[n]=s.current_kind
 links[n]=dict(parent=next((x.parent for x in m.parentage if x.child==n),None),children=sorted(x.child for x in m.parentage if x.parent==n),blocking=sorted(x.story for x in m.dependencies if x.prerequisite==n),blocked_by=sorted(x.prerequisite for x in m.dependencies if x.story==n))
 for field,value in links[n].items():
  v=heads[n].fields.get(field.replace('_','-'))
  if field!='parent':v=sorted(v or [])
  if v!=value:print("DIFF",n,field,v,value)
print("state variations",[(s.story,s.state,heads[s.story].fields.get("state")) for s in m.stories if heads[s.story].fields.get("state") and s.state!=heads[s.story].fields.get("state")])
hist=[]
for n in sorted(heads):
 es=rows[n]
 if heads[n].fields.get('state')!='done' or any(e.event_type in ('core.state.entered','core.lifecycle.transitioned') for e in es):continue
 path=heads[n].path
 assert [e.event_type for e in es]==['core.epic-supplement.recorded','core.spike.acceptance.recorded' if kinds[n]=='spike' else 'core.delivery.recorded','core.evidence.recorded']
 assert all(e.provenance['route']=='manual-bootstrap' and e.provenance['runtime_transition'] is False for e in es)
 hist.append(dict(story=n,kind=kinds[n],links=links[n],header=h(read(path)),events=h(read(path.removesuffix('story.md')+'events.jsonl'))))
pairs=sorted([n,v['parent']] for n,v in links.items() if v['parent'] and kinds[v['parent']]!='epic')
raw=rfc8785.dumps(dict(records=hist,parents=pairs));(d/'history.json').write_bytes(raw)
(d/'links.json').write_text(json.dumps(links))
print(len(links),len(m.parentage),len(m.dependencies),len(hist),len(pairs),h(raw))
print('actors missing',sum(e.actor is None for e in m.events),'bucket',sum(x.path.split('/')[2]!=f'{x.story//100:03d}' for x in heads.values()))
