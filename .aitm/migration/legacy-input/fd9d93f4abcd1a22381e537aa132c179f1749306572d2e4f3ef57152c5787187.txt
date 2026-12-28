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
n=int(sys.argv[2])
def remote():
 return subprocess.check_output(["git","-C",tmp/"fixture-planning","rev-parse","records"],text=True).strip()
def life():
 path=story_event_path(n)
 return fold(repo.read_blobs(repo.tip().tree,(path,))[path].splitlines(keepends=True),core_reducers()).domains['lifecycle']
def current():return life().workflow_state.state_id
assert hashlib.sha256(Path('aitm-workflow.toml').read_bytes()).hexdigest()=='023b0d682944f055269b7fda848ee6133917b364400fada44038a2aceab400e9'
def call(*args):
 print('before',n,current(),remote(),args[0],flush=True)
 out=CliRunner().invoke(build_cli(),['--json',*map(str,args)])
 if not out.stdout:raise AssertionError(out.output) from out.exception
 r=json.loads(out.stdout);r=r.get('result',r)
 print('outcome',r['local'],r.get('publication'),current(),repo.tip().revision,remote(),flush=True)
 if r['local']!='completed':
  print(json.dumps(r),flush=True)
  sys.exit(2)
 return r
paths={role:f'.aitm/stories/9000/{n}/{role}/current.md' for role in ('design','plan')}
lease=Workspace(anchor).lookup(StoryRef(story=n))
if lease is None:
 lease=Binding.model_validate_json(call('bind',n,'--session','Codex-1457','--path',paths['design'],'--path',paths['plan'])['evidence'][0])
flags=('--binding',lease.identity,'--generation',lease.generation,'--session',lease.session)
def doc(role):
 path=paths[role]
 if role in life().accepted_documents:return
 raw=(tmp.parent/'leaf'/'docs'/(role+'.md')).read_bytes()
 f=Path(path);f.parent.mkdir(exist_ok=True,parents=True)
 if not f.exists():f.write_bytes(raw);call('sync',n,*flags,'--path',path)
 assert f.read_bytes()==raw
 bundle=tmp.parent/'leaf'/'reviews'/role/'portable'
 assert bundle.exists()
 mapping=tmp/('leaf-'+role+'-identities.json')
 people=[dict(namespace='story-900002',session=a,provider=b) for a,b in (('Codex-1457','openai'),(role,'xai'))]
 mapping.write_text(json.dumps(dict(evidence="Distinct direct CLI review sessions recorded with #1457",bindings=[dict(participant=p,session_id=p["session"],provider_family=p["provider"]) for p in people])))
 review=('--story',n,'--doc',path,*flags,'--identity-map',mapping)
 if not (tmp/('leaf-'+role+'-import')).exists():
  call('review','import',bundle,*review,'--expected-base',hashlib.sha256(raw).hexdigest())
  (tmp/('leaf-'+role+'-import')).touch()
 log=story_event_path(n)
 evidence=fold(repo.read_blobs(repo.tip().tree,(log,))[log].splitlines(keepends=True),core_reducers()).domains['evidence']
 ids=list(evidence.document_reviews)
 call(role,'accept',*review,'--review',ids[-1])
target=sys.argv[3]
if target=='accept':
 doc('plan')
 print('plan',life().accepted_documents['plan'].canonical_digest)
else:
 assert current()==sys.argv[4]
 result=call('promote',n,*flags,'--target',target)
 print('binding',Workspace(anchor).lookup(StoryRef(story=n)).purpose)
 assert current()==target and remote()==repo.tip().revision
