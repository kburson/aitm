from pathlib import Path
import subprocess,json,hashlib,os
from types import SimpleNamespace as NS
from aitm_core.models.operations import story_event_path
from aitm_core.events import fold,core_reducers
from aitm_core.machine.guards import core_guard
from aitm_core.machine.kinds import evaluate_kind_guard, SourceSnapshot
from aitm_core.documents import canonicalize
from aitm_core.models.documents import DocumentSchema
from aitm_core.managed.targets import pin_target_parent
def git(*args):return subprocess.check_output(['git','-C','sim.git',*args])
def oid(ref):return git('rev-parse',ref).decode().strip()
def read(rev,name):return git('show',rev+':'+name)
def sha(b):return hashlib.sha256(b).hexdigest()
def life(rev,n):return fold(read(rev,story_event_path(n)).splitlines(keepends=True),core_reducers()).domains['lifecycle']
base,code=Path('after-migration').read_text().splitlines()
assert code==oid('trunk')==Path('declaration').read_text().strip()
tip=oid('planning')
assert base=='5b0a485465382b6b3c7170703c4d54e8a6d808e4'
git('merge-base','--is-ancestor',base,tip)
steps=git('rev-list','--reverse',base+'..'+tip).decode().splitlines()
print('base',base,'trunk',code,'successors',steps)
child=story_event_path(1458);parent=story_event_path(1455)
prefix='.aitm/stories/014/1455/'
for i,rev in enumerate(steps):
 paths=git('diff','--name-only',rev+'^',rev).decode().splitlines()
 print(rev,len(paths),'paths')
 assert all(v.startswith(('.aitm/operations/',prefix+'evidence/reviews/',prefix+'evidence/review-identities/')) or v in {parent,prefix+'plan/association.md',child} for v in paths),paths
 assert (child in paths)==(i==len(steps)-1)
pc=life(base,1455); cc=life(base,1458)
p=life(tip,1455); c=life(tip,1458)
assert p.workflow_state==pc.workflow_state and p.workflow_state.state_id=='dev' and pc.relationships==p.relationships
assert c.workflow_state.state_id=='plan' and c.relationships==cc.relationships
assert c.relationships.parent==1455 and 1458 in p.relationships.children and c.relationships.blocked_by==(1456,1457) and c.relationships.blocking==(1459,)
assert c.model_copy(update={'target_backfill':None})==cc and cc.delivery_target is None and c.jit is None
assert c.description and c.description.content_hash=='b52ab4e404574d9ac7a7c71d3bfe22dc513b36966c5c6f8e2dd09164d3113548'
for path in [child,parent]:
 orig=read(base,path);new=read(tip,path)
 assert new.startswith(orig)
 types=[json.loads(line)['type'] for line in new[len(orig):].splitlines()]
 print(path,types)
 if path==child:assert types==['core.delivery.target-backfilled']
 else:assert types.count('core.doc.accepted')==1 and all(v.startswith('core.doc-review.') or v=='core.doc.accepted' for v in types)
a=p.accepted_documents['plan'];raw=read(tip,a.path)
assert raw==Path('docs/association.md').read_bytes() and sha(raw)==a.raw_digest=='3cac75d6e2f9af84d918e65ea4442461faa8fd21d2d9f229c19dc4a66142af39'
assert canonicalize(raw,DocumentSchema()).canonical_sha256==a.canonical_digest
assert a.policy_digest==c.accepted_documents['plan'].policy_digest==json.loads(read(base,'.aitm/migration-receipt.json'))['declaration_hash']
assert a.levels==('xpr',) and b'Section 30, Activate the installation, belongs to #1458 under #1455.' in raw
assert any(read(tip,k)==Path('reviews/association/portable/review-manifest.md').read_bytes() for k in a.review_refs if k.endswith('review-manifest.md'))
class Reader:
 def read(self,snapshot,paths):return {k:read(snapshot,k) for k in paths}
t=c.delivery_target;fact=c.target_backfill
assert (t.repository,t.ref)==('kburson/aitm','refs/heads/trunk') and fact.source.ref=='refs/heads/fixture-1470-source' and fact.observed_commit==code
assert fact.evidence==('file-only:refs/heads/trunk:'+code,) and fact.target_incarnation is None and fact.source_incarnation is None
rr,m=pin_target_parent(Reader(),tip,a.policy_digest,1458,t,c,None,None)
assert {x.path for x in rr}=={a.path,parent} and m is None
print('parent',a.raw_digest,a.canonical_digest,'verified association and parent read set')
print('target',t,'observed',code,'parent state',p.workflow_state.state_id,'child state',c.workflow_state.state_id,'origin',c.graduation.source_kind)
blobs={v.path:read(tip,v.path) for v in c.accepted_documents.values()}
for v in c.accepted_documents.values():assert sha(blobs[v.path])==v.raw_digest
call=NS(identifier='core.epic.children-ready',story=c,phase='onExit',blobs=blobs,policy_digest=a.policy_digest)
x=core_guard(call,leaf_hours=4,kind_requirements=None,story_exit_guards=None)
call.identifier='core.plan.pickup-basis-current'
y=evaluate_kind_guard(call,source=SourceSnapshot(commit=code,tree=oid('trunk^{tree}')),aggregate=None)
assert (x.status,x.code,y.status,y.code)==('pass','child-readiness-inapplicable','blocked','accepted-plan-source-drifted')
print(x.status,x.code,y.status,y.code)
assert oid('planning')==tip and oid('trunk')==code
print('verified',tip)
