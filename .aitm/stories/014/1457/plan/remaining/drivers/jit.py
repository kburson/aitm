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
assert current()=='plan' and n==900002
plan=life().accepted_documents["plan"]
assert hashlib.sha256(repo.read_blobs(repo.tip().tree,(plan.path,))[plan.path]).hexdigest()=='e91afb45452f0c3ea20119753dfca40c59d1341fad5dbb65b1dfd80df7029988'
def coords(l):
 return ('--binding',l.identity,'--generation',l.generation,'--session',l.session)
att='offline-1457-1'
branch='refs/heads/fixture-900002'
source='8620726aa297177c963ebdc5da6d9f9e75466b2d'
tree='912c695cff46be025030f2709c26340e53cd5d58'
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
assert git('rev-parse','trunk')==source and git('rev-parse',source+'^{tree}')==tree
grantpath=f'.aitm/stories/9000/{n}/attachments/pickup.json'
if lease.active and lease.purpose=='planning':
 call('unbind',n,*coords(lease),'--path',plan.path)
 lease=Workspace(anchor).lookup(StoryRef(story=n))
if not lease.active:
 call('bind',n,'--implementation','--attempt',att,'--session','Codex-1457','--session-namespace','story-900002','--session-provider','openai','--branch',branch,'--branch-mode','create','--commit',source,'--tree',tree,'--path',plan.path,'--path',grantpath)
 lease=Workspace(anchor).lookup(StoryRef(story=n))
assert lease.active and lease.purpose=='implementation' and lease.branch==branch and lease.attempt==att
print("implementation",lease.generation,lease.branch,lease.attempt,git('rev-parse',branch),flush=True)
flags=coords(lease)
call('jit','--story',n,*flags,'--attempt',att,'--attempt-generation',lease.generation,'--baseline',source,'--coverage',plan.path,'--coverage','tools/board_sync','--coverage','tests','--coverage','aitm-workflow.toml','--coverage','aitm.user.toml')
assert remote()==repo.tip().revision
