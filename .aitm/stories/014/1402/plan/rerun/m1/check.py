import sys,subprocess,json,hashlib,sysconfig,zipfile
from pathlib import Path
from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration import v0
h,c,d=sys.argv[1:];d=Path(d)
def sha(x):return hashlib.sha256(x).hexdigest()
for w in sorted((d/'wheels').glob('*.whl')):
 p=w.name.split('-')[0]
 with zipfile.ZipFile(w) as z:
  names=[n for n in z.namelist() if n.startswith(p+'/') and not n.endswith('/')]
  assert names and all((d/'src/packages'/p.replace('_','-')/'src'/n).read_bytes()==z.read(n)==(Path(sysconfig.get_path('purelib'))/n).read_bytes() for n in names)
  print(p,len(names),sha(w.read_bytes()))
raw=(d/'baseline.map').read_bytes()
assert sha(raw)=='e044b84b7c252ab07e8f7b0fc112b0065952922a2274d783819cc01b3234ec66'
old=json.loads(raw)
moves=[e for e in old['opaque'] if e['event_type']=='core.story.updated']
assert sorted((e['story'],e['origin']['line']) for e in moves)==[(1238,3),(1402,16),(1438,3),(1439,3),(1440,3),(1440,11),(1441,3),(1441,8),(1442,3),(1442,8)]
old['events']=sorted(old['events']+moves,key=lambda e:(e['origin']['path'],e['origin']['line']))
old['opaque']=[e for e in old['opaque'] if e not in moves]
cuts=[b for b in old['blockers'] if b['affected_operation']=='cutover']
assert sorted((b['path'],b['line'],b['code']) for b in cuts)==sorted((e['origin']['path'],e['origin']['line'],'unsupported-required-legacy-event') for e in moves)
old['blockers']=[b for b in old['blockers'] if b not in cuts]
def key(e):return e.origin.path,e.origin.line,e.origin.raw_digest
def git(*args):return subprocess.check_output(['git',*args])
def verify(t,e,label):
 o=e['origin'];row=git('show',t+':'+o['path']).splitlines(True)[o['line']-1]
 assert sha(row)==o['raw_digest']
 v=json.loads(row)
 assert v.get('type',v.get('event'))==e['event_type']
 if label=='restored':assert v['data']==e['data'] and v['provenance']==e['provenance']
 print(label,o['path'],o['line'],o['raw_digest'],e['event_type'],'mapped')
for t in (h,c):
 data=Path(t+'.1').read_bytes();result=json.loads(data);report=json.loads(result['evidence'][0])
 assert report['input_tip']==t and result['publication']=='not-applicable' and result['local']=='completed'
 i=inventory_v0(t);m=v0.map_v0(i);a=json.loads(m.model_dump_json())
 assert len(m.events)==report['transformations']['event_count'] and len(i.headers)==report['transformations']['story_count']
 assert len(m.opaque)==report['deviations']['opaque_event_count']==3 and a['opaque']==old['opaque'] and [e.story for e in m.opaque]==[1158]*3
 assert a['blockers']==report['deviations']['required']==old['blockers']
 events={key(e):e for e in m.events}
 assert len(i.records)==len(events)+3==len(m.events)+3 and {key(r) for r in i.records}==set(events)|{key(e) for e in m.opaque}
 keys=[]
 for b in m.blockers:
  assert b.affected_operation=='issuance'
  e,=[e for e in m.events if key(e)[:2]==(b.path,b.line)]
  k=e.data['plan_key'];assert k and v0.entry_reserved(m,1445,k)
  keys.append((*key(e),k))
 fingerprint=sha(repr(sorted(keys)).encode())
 assert len(keys)==52 and fingerprint=='58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd' and not v0.entry_reserved(m,1445,'1445-unobserved-control')
 if t==h:
  assert sha(data)=='b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb'
  assert a==old and (len(i.headers),len(i.records),len(events))==(824,9801,9798)
  for e in moves: verify(t,e,'restored')
  base=events
 else:
  assert all(events[k]==e for k,e in base.items())
  adds=set(events)-set(base)
  diff=git('diff','--numstat',h,c,'--','**/events.jsonl').decode().splitlines()
  assert all(line.split()[1]=='0' for line in diff)
  assert len(adds)==sum(int(line.split()[0]) for line in diff)
  for k in sorted(adds):verify(t,events[k].model_dump(mode='json'),'added')
 r=next(x for x in i.records if x.file_story==1402 and x.origin.line==16)
 bad=r.model_copy(update={'envelope':dict(r.envelope,type='core.unrecognized.required')})
 mutant=i.model_copy(update={'records':tuple(bad if x is r else x for x in i.records)})
 stop,=[b for b in v0.map_v0(mutant).blockers if b.affected_operation=='cutover']
 assert (stop.path,stop.line,stop.code)==(r.origin.path,16,'unsupported-required-legacy-event')
 print(t,len(i.headers),len(i.records),len(m.events),len(m.opaque),len(keys),fingerprint,'cutover blockers 0, injected',stop.code)
