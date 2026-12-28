from pathlib import Path
import os,subprocess,json,hashlib,rfc8785,difflib
from types import SimpleNamespace as NS
from aitm_core.migration.apply import _description,_authored_prose,SourceContext,_story_files,load_profile,inventory_v0,map_v0
from aitm_core.migration.prepare import _configuration
from aitm_core.migration import evidence as ev
from aitm_core.events import fold,core_reducers
from aitm_core.machine.guards import core_guard
from aitm_core.machine.kinds import evaluate_kind_guard,SourceSnapshot
from aitm_core.documents import _parse
from aitm_core.models.lifecycle import Relationships
from aitm_core.store.objects import Repository
from aitm_core.models.operations import story_event_path
def sha(b):return hashlib.sha256(b).hexdigest()
def git(repo,*args):return subprocess.check_output(['git','-C',repo,*args])
p=Path(os.environ['P']);r=Path(os.environ['R']);n=Path(os.environ['N'])
repo=Path('copy').resolve(); shared=r/'sim.git'
folder='.aitm/stories/014/1458/'; story=folder+'story.md'; idx=ev.PATH
base='b0d396fca56068897e01b646185bc6f66af180a2'
origin='6eca82726d3ab6422e9e903e942c138a10e5b204'
def read(path):return git(repo,'show',base+':'+path)
def readprior(path):return git(shared,'show','planning:'+path)
orig=read(story)
assert sha(orig)=='abc71eee9a24f2b51fe72fe3641081b0b3966219e3964378a9eb3527aa4c2255'
assert git(p,'rev-parse','HEAD').decode().strip()==origin and orig==git(p,'show',origin+':'+story)
design=Path('docs/design.md').read_bytes()
assert sha(design)=='8d07dca84af5c4f38f7020831c554b4e82e0fd9ee89f3333b9b310c0534b1d69'
assert sha(Path('docs/plan.md').read_bytes())=='2cc6d7a89d657053d6570b6308e0ec0275f3e317227369f1239be39fbe88fdc3'
assert _description(1458,*_authored_prose(NS(fields=_parse(orig).header),orig)) is None
def life(raw):return fold(raw.splitlines(keepends=True),core_reducers()).domains['lifecycle']
def guard(l):
 return core_guard(NS(identifier='core.story.description-complete',story=l),leaf_hours=4,kind_requirements=None,story_exit_guards=None).status
prior=life(readprior(story_event_path(1458)))
assert guard(prior)=='blocked' and prior.description is None
print('before',sha(orig),'parser absent, retained copy description guard blocked')
old=read(idx);selection=json.loads(old);current=selection['planning']
assert sha(orig)==current['header']
assert sha(read(folder+'events.jsonl'))==current['events']
assert not {'plan_key','from','source_kind'} & json.loads(read(folder+'events.jsonl').splitlines()[0])['data'].keys()
for role in ['design','plan']:
 rec=current[role]; f=rec['artifact']
 assert read(f)==(p/f).read_bytes() and sha(read(f))==rec['raw']
 print(role,rec['raw'])
amend=read(current['design']['artifact']).decode()
assert 'Give the owner the comparison' in amend
want,goal=amend.split('Deliver ',1)[1].split('. This design')[0].split(', ',1)
scope=' '.join(i[2:] for i in orig.decode().split('### Evidence still required\n\n')[1].split('\n\n')[0].splitlines() if i.startswith('- '))
insert=design[design.index(b'As the owner\n'):design.index(b'## Historical basis')]
def fix(v):
 if insert in v:return v
 assert v==orig and v.count(b'## Tracking correction')==1
 return v.replace(b'## Tracking correction',insert+b'## Tracking correction')
after=fix(orig)
assert fix(after)==after and after.replace(insert,b'')==orig
assert _parse(after).header==_parse(orig).header and all(b'/pull/'+str(i).encode() in after for i in (1464,1466,1467))
print('candidate',sha(after),'idempotent, original bytes preserved, header and PR links intact')
Path('candidate.md').write_bytes(after)
Path('repair.diff').write_text(''.join(difflib.unified_diff(orig.decode().splitlines(True),after.decode().splitlines(True),'a/'+story,'b/'+story)))
source=SourceSnapshot(commit=git(shared,'rev-parse','trunk').decode().strip(),tree=git(shared,'rev-parse','trunk^{tree}').decode().strip())
cfg=_configuration(git(shared,'show','trunk:aitm.user.toml'))
workflow=git(shared,'show','trunk:aitm-workflow.toml')
profile=load_profile(NS(revision=source.commit,tree=source.tree,config=cfg,workflow=NS(path='aitm-workflow.toml',content=workflow,digest=sha(workflow))))
assert next(s.on_exit for s in profile.states if s.id=='plan')==('core.epic.children-ready','core.plan.pickup-basis-current')
def exits(l,blobs,expect):
 assert l.workflow_state.state_id=='plan'
 call=NS(identifier='core.epic.children-ready',story=l,phase='onExit',blobs=blobs,policy_digest=l.accepted_documents['plan'].policy_digest)
 a=core_guard(call,leaf_hours=4,kind_requirements=None,story_exit_guards=None)
 call.identifier='core.plan.pickup-basis-current'
 b=evaluate_kind_guard(call,source=source,aggregate=None)
 print('Plan',a.status,a.code,b.status,b.code)
 assert (a.status,a.code)==('pass','child-readiness-inapplicable') and (b.status,b.code)==expect
 assert l.delivery_target is None
def project(tip,changed):
 inv=inventory_v0(tip,reader=Repository(repo,'refs/heads/planning'))
 m=map_v0(inv)
 assert not any(b.affected_operation=='cutover' for b in m.blockers)
 print('mapping',tip,len(m.stories),len(m.issuance_aliases))
 headers={h.story:h for h in inv.headers}
 rows={i:[e for e in m.events if e.story==i] for i in (1456,1457,1458)}
 files={}
 for k in [idx,*[f'.aitm/stories/014/{i}/{name}' for i in rows for name in ('story.md','events.jsonl')]]:
  files[k]=(repo/k).read_bytes() if k in (story,idx) and changed else read(k)
 for ref in (current['design'],current['plan'],*[i['result'] for i in selection['deliveries']]):
  files[ref['artifact']]=read(ref['artifact'])
  for k in git(repo,'ls-tree','-r','--name-only',base,ref['bundle']).decode().splitlines():files[k]=read(k)
 blocked=tuple(sorted(e.prerequisite for e in m.dependencies if e.story==1458))
 rel=Relationships(parent=next(v.parent for v in m.parentage if v.child==1458),blocked_by=blocked,blocking=tuple(sorted(v.story for v in m.dependencies if v.prerequisite==1458)))
 assert rel==prior.relationships and blocked==(1456,1457)
 def reconcile():
  dec=NS(configuration=cfg,deviations=['evidence-'+sha(files[idx])],declaration_hash=sha(b'test context only'),expected_tip=tip)
  return ev.reconcile(dec,files,headers,rows,{1458:blocked})
 if changed:
  fresh=files[idx];files[idx]=old
  try:reconcile()
  except ValueError as e:
   assert 'selected legacy identity' in str(e);print('stale index rejected',e)
  else:raise AssertionError()
  files[idx]=fresh
 credits=reconcile()
 assert all(credits[i].delivery for i in (1456,1457))
 context=SourceContext(profile,files,'2026-12-27T21:00:00Z',{story:'100644'}, {})
 made=_story_files(headers[1458],next(s for s in m.stories if s.story==1458),tuple(rows[1458]),rel,context,'test-1470',opaque=(),aliases=(),retained_paths=(),credit=credits[1458])
 l=life(made[story_event_path(1458)])
 assert l.relationships==rel and l.estimates==prior.estimates and l.graduation.issue==prior.graduation.issue and l.graduation.source_kind=='draft'
 for role in ('design','plan'):
  assert _parse(made[l.accepted_documents[role].path]).body==read(current[role]['artifact'])
 assert guard(l)==('pass' if changed else 'blocked')
 print('description',guard(l),'refinement',l.estimates['refine'],'links',rel)
 if changed:
  d=l.description
  assert (d.actor,d.want,d.so_that,d.scope)==('the owner',want,'I can '+goal+'.',scope)
  print('four exact values match, description digest',d.content_hash)
 else:assert l.description is None
 exits(l,made,('blocked','accepted-plan-source-drifted'))
 return len(m.issuance_aliases)
count=project(base,False)
(repo/story).write_bytes(after)
git(repo,'add','--',story)
stale_tree=git(repo,'write-tree').decode().strip()
stale_tip=git(repo,'commit-tree',stale_tree,'-p',base,'-m','Stale index control').decode().strip()
stale_inv=inventory_v0(stale_tip,reader=Repository(repo,'refs/heads/planning'))
stale_h=next(h for h in stale_inv.headers if h.story==1458)
stale_rows=[e for e in map_v0(stale_inv).events if e.story==1458]
try:ev._match(ev.Selection.model_validate_json(old).planning,{folder+'events.jsonl':read(folder+'events.jsonl')},stale_h,stale_rows)
except ValueError as e:
 assert 'selected legacy identity' in str(e)
 print('pre-repin control rejected',e)
else:raise AssertionError()
current['header']=sha(after)
fresh=rfc8785.dumps(selection)
assert fresh==old.replace(sha(orig).encode(),sha(after).encode())
(repo/idx).write_bytes(fresh)
git(repo,'add','--',story,idx)
tree=git(repo,'write-tree').decode().strip()
tip=git(repo,'commit-tree',tree,'-p',base,'-m','Isolated #1470 record check').decode().strip()
assert set(git(repo,'diff','--name-only',base,tip).decode().splitlines())=={story,idx}
assert project(tip,True)==count
print('prior copy only')
path=prior.accepted_documents['plan'].path
exits(prior,{path:readprior(path)},('pass','accepted-pickup-basis-current'))
result=json.loads((n/'promote.json').read_bytes())
assert result['evidence'][-1]=='qualified-transition-preparation-unavailable' and not result['pending']
print('retained preparation',result['evidence'][-1],'no new preparation')
