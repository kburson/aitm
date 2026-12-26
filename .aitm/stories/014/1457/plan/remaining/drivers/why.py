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
before=remote()
out=CliRunner().invoke(build_cli(),["--json","explain",str(n),"--anchor",str(tmp/"anchor"),"--installation",str(state_directory(repo)/"installation.json"),"--refresh"])
if not out.stdout:raise AssertionError(out.output) from out.exception
result=json.loads(out.stdout)
assert before==remote()
result=result.get("result",result)
if "read" not in result:print(str(result)[:480]);raise AssertionError
row=result['read']
assert row['commit']==before
t=row['transition']
print('published',before,'state',row['rows'][0]['state'],'toward',t['target'],'outcome',t['outcome'],'reason',t.get('reason'))
for g in t['guards']:print(g['slot'],g['guard'],g['status'],g['code'])
assert current_state==row['rows'][0]['state'] if (current_state:=life().workflow_state.state_id) else False
assert repo.tip().revision==remote()==before
