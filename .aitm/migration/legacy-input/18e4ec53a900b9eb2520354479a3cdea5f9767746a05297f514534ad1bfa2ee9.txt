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
assert lease.active and lease.purpose=="implementation"
before=remote()
try:call('managed','pickup',n,*flags,'--target','dev')
except SystemExit as e:
 assert e.code==2 and before==remote()==repo.tip().revision and current()=='plan'
else:raise AssertionError("unexpected default permission")
