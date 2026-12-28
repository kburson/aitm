"""Only use installed entry points on the network-denied copy."""
import sys,os,subprocess,json,hashlib
from pathlib import Path
from aitm_core.cli.app import build_cli
from aitm_core.models.binding import Binding,StoryRef
from aitm_core.setup.init import _active_installation
from aitm_core.services import preflight_policy
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from aitm_core.events import fold,core_reducers
from aitm_core.models.operations import story_event_path
from aitm_core.setup.journal import state_directory
from typer.testing import CliRunner
tmp=Path(sys.argv[1])
os.chdir(tmp/'root')
anchor,_=_active_installation(Repository(Path.cwd(),'refs/heads/records'))
repo=anchor.repository
policy=preflight_policy(anchor).policy
n=900001
def remote():
 return subprocess.check_output(["git","-C",tmp/"fixture-planning","rev-parse","records"],text=True).strip()
def life():
 path=story_event_path(n)
 return fold(repo.read_blobs(repo.tip().tree,(path,))[path].splitlines(keepends=True),core_reducers()).domains['lifecycle']
def current():return life().workflow_state.state_id
def call(*args):
 prior=remote()
 out=CliRunner().invoke(build_cli(),['--json',*map(str,args)])
 if not out.stdout:raise AssertionError(out.output) from out.exception
 r=json.loads(out.stdout);r=r.get('result',r)
 print(args[:2],r['local'],r.get('publication'),remote(),flush=True)
 if args[-1]=='dev':
  print('Dev decision',json.dumps(r),flush=True)
  print('after',current(),list(life().relationships.children),prior,remote())
  assert remote()==prior and current()=='plan' and not life().relationships.children
  assert r['local']!='completed'
  return r
 assert r['local']=='completed',r
 if args[0]=='promote' and args[-1] in ('refine','ready-for-plan','plan'):
  assert remote()==repo.tip().revision
  for prefix,rc in [('set-',75),('verify-',0)]:
   code=subprocess.run([sys.executable,'-IB',Path(__file__).with_name('stage.py'),tmp,prefix+args[-1]],cwd=tmp.parent).returncode
   assert code==rc,(code,rc)
 return r
paths={role:f'.aitm/stories/9000/{n}/{role}/current.md' for role in ('design','plan')}
if current()=='backlog' and not life().description:
 assert (tmp/'backlog-verified').read_text().strip()==remote()
 (tmp/'anchor').write_text(anchor.store.model_dump_json())
 (tmp/'scope.md').write_text('Opt-in single-issue Blocked-By preview with sorted additions and removals. Preserve default output. Zero writes.\n')
 call('describe',n,'--title','Review Blocked-By changes for one issue','--as','Operator','--want','see exact blockers to add or remove','--so-that','I can check before syncing','--scope-file',tmp/'scope.md','--anchor',tmp/'anchor','--installation',state_directory(repo)/'installation.json')
lease=Workspace(anchor).lookup(StoryRef(story=n))
if lease is None:
 lease=Binding.model_validate_json(call('bind',n,'--session','Codex-1457','--path',paths['design'],'--path',paths['plan'])['evidence'][0])
flags=('--binding',lease.identity,'--generation',lease.generation,'--session',lease.session)
def doc(role):
 path=paths[role]
 if role in life().accepted_documents:return
 raw=(tmp.parent/'docs'/(role+'.md')).read_bytes()
 f=Path(path);f.parent.mkdir(exist_ok=True,parents=True)
 if not f.exists():f.write_bytes(raw);call('sync',n,*flags,'--path',path)
 assert f.read_bytes()==raw
 bundle=tmp.parent/'reviews'/role/'portable'
 assert bundle.exists()
 mapping=tmp/(role+'-identities.json')
 people=[dict(namespace='story-900001',session=a,provider=b) for a,b in (('Codex-1457','openai'),(role,'xai'))]
 mapping.write_text(json.dumps(dict(evidence="Distinct direct CLI review sessions recorded with #1457",bindings=[dict(participant=p,session_id=p["session"],provider_family=p["provider"]) for p in people])))
 review=('--story',n,'--doc',path,*flags,'--identity-map',mapping)
 if not (tmp/(role+'-import')).exists():
  call('review','import',bundle,*review,'--expected-base',hashlib.sha256(raw).hexdigest())
  (tmp/(role+'-import')).touch()
 log=story_event_path(n)
 evidence=fold(repo.read_blobs(repo.tip().tree,(log,))[log].splitlines(keepends=True),core_reducers()).domains['evidence']
 ids=list(evidence.document_reviews)
 call(role,'accept',*review,'--review',ids[-1])
if current()=='backlog':call('promote',n,*flags,'--target','design')
if current()=='design':
 doc('design')
 call('promote',n,*flags,'--target','refine')
if current()=='refine':
 if 'refine' not in life().estimates:call('estimate','--story',n,*flags,'--phase','refine','--hours','3.5','--size','S','--priority','P1','--source','offline','--rationale','One preview child in disconnected rehearsal')
 call('promote',n,*flags,'--target','ready-for-plan')
if current()=='ready-for-plan':call('promote',n,*flags,'--target','plan')
assert current()=='plan'
doc('plan')
print('parent before Dev',current(),list(life().relationships.children),life().accepted_documents["plan"].canonical_digest,flush=True)
call("promote",n,*flags,"--target","dev")
