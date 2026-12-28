import os,sys,json,subprocess,hashlib,datetime
from pathlib import Path
from dataclasses import replace
from aitm_core.store.objects import Repository
from aitm_core.services import backend,load_installation
from aitm_core.models.common import StoreAnchor,RefObservation
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner,story_event_path
from aitm_core.graduation import GraduationService
from aitm_core.managed.targets import pin_target_parent,backfill_target,TargetBackfillRequest,TargetUnavailable,_story
from aitm_core.providers.githost import FetchResult,RemoteRef
from aitm_core.store.refs import RefIdentity
d=Path(os.environ['D']);remote=d/'sim.git'
def git(*a):return subprocess.check_output(['git',*a]).decode().strip()
def observed(ref):return git('-C',str(remote),'rev-parse','--verify',ref)
def tip():return observed('refs/heads/planning')
assert Path.cwd()==d/'observer' and git('remote','get-url','origin')==remote.as_uri()
anchor=StoreAnchor.model_validate_json((d/'observer.anchor').read_bytes())
assert anchor.planning_remote=='origin' and anchor.code_default_ref=='refs/heads/trunk'
rep=Repository(Path.cwd(),anchor.planning_ref)
inst=load_installation(rep,anchor)
assert inst.code_repository=='kburson/aitm' and observed(anchor.code_default_ref)==(d/'declaration').read_text().strip()==git('rev-parse','trunk')
owner=OperationOwner(actor=EventActor(kind='tool',harness='Codex-1470-offline'))
service=GraduationService(inst,owner)
prepared=service.policy()
snap=service.snapshot(prepared)
policy=prepared.policy.source.digest
store=backend(rep,anchor)
assert snap.revision==tip()==git('rev-parse','planning')
before=tip()
print('verified shared tip',before,'policy',policy)
c=_story(store,snap,1458)[1]; p=_story(store,snap,1455)[1]
assert p.workflow_state.state_id=='dev' and c.workflow_state.state_id=='plan'
assert c.relationships.parent==1455 and 1458 in p.relationships.children and c.relationships.blocked_by==(1456,1457)
assert c.description and c.graduation.source_kind=='draft' and c.jit is None
assert all(c.accepted_documents[k].policy_digest==policy for k in ('plan','design'))
print('child',c.relationships,c.description.content_hash,c.delivery_target)
source=DeliveryTarget(repository=inst.code_repository,ref='refs/heads/fixture-1470-source')
target=DeliveryTarget(repository=inst.code_repository,ref=anchor.code_default_ref)
mode=sys.argv[1]
if mode=='before':
 assert not p.accepted_documents and c.delivery_target is None
 try:pin_target_parent(store,snap,policy,1458,target,c,None,None)
 except TargetUnavailable as e:
  assert str(e)=='The exact accepted parent plan is unavailable.'
  print('before',e)
 else:raise AssertionError()
 assert tip()==before
 sys.exit()
plan=p.accepted_documents['plan']
assert plan.path=='.aitm/stories/014/1455/plan/association.md' and plan.policy_digest==policy
doc=store.read(snap,(plan.path,))[plan.path]
assert doc==(d/'docs/association.md').read_bytes() and hashlib.sha256(doc).hexdigest()==plan.raw_digest=='3cac75d6e2f9af84d918e65ea4442461faa8fd21d2d9f229c19dc4a66142af39'
reads,managed=pin_target_parent(store,snap,policy,1458,target,c,None,None)
assert {r.path for r in reads}=={story_event_path(1455),plan.path} and managed is None
print('parent accepted',plan.raw_digest,'parent check passed',len(reads),'reads')
assert mode in ('deny','record','repeat')
assert git('rev-parse',source.ref)==observed(target.ref)
if mode=='repeat':assert c.delivery_target==target and c.target_backfill.source==source
else:assert c.delivery_target is None
request=TargetBackfillRequest(story=1458,operation_id='offline-1470-'+mode,owner=owner,at=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),source=source,target=target)
def authorize(req,snapshot,digest):
 return req==request and snapshot==snap and digest==policy and tip()==before and req.owner.extension is None and req.target_incarnation is None
def observe(ref):
 assert ref==target and mode=='record'
 oid=observed(ref.ref)
 assert oid==(d/'declaration').read_text().strip()
 return FetchResult(target=RemoteRef(repository=ref.repository,ref=RefIdentity(ref.ref)),status='observed',observation=RefObservation(ref=ref.ref,remote=ref.repository,observed_commit=oid),evidence=('file-only:refs/heads/trunk:'+oid,))
actual=request if mode!='deny' else replace(request,target=DeliveryTarget(repository=inst.code_repository,ref='refs/heads/other'))
out=backfill_target(inst,actual,authorize=authorize,observe=observe)
print(mode,out.model_dump_json(),tip())
if mode=='deny':
 assert out.local=='refused' and 'Explicit target authority is required.' in out.evidence and tip()==before
else:
 assert out.local=='completed' and out.publication=='verified' and not out.pending
 assert (tip()!=before)==(mode=='record')
 if mode=='record':assert observed('planning^')==before
