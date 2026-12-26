import os,sys,subprocess,json,hashlib
from pathlib import Path
from aitm_core.verification.guards import latest_managed_pre_push,current_attempt
from aitm_core.events import fold,core_reducers
os.chdir(sys.argv[1])
def git(repo,*args):return subprocess.check_output(['git','-C',repo,*args])
pub=git('fixture-planning','rev-parse','records').decode().strip()
local=git('root','rev-parse','records').decode().strip()
assert pub=='027e4069c653c404c3175f90825048b5faef6171' and git('root','rev-parse','records^').decode().strip()==pub
f,=git('root','diff','--name-only',pub,local).decode().splitlines()
assert f.startswith('.aitm/operations/')
raw=git('root','show',local+':'+f)
op=json.loads(raw)
assert op['base']==pub and op['command']['local']=='refused' and op['reason']=='guard-refused'
print('shared',pub,'local',local,'sole addition',f,hashlib.sha256(raw).hexdigest())
for g in op['guards']:
 print(g['slot'],g['guard'],g['ok'],g['code'])
 assert g['code']=='unavailable:candidate-capture-unavailable' and not g['ok']
assert {g['slot'] for g in op['guards']}=={'onExit','onEnter'}
path='.aitm/stories/9000/900002/events.jsonl'
events=git('fixture-planning','show',pub+':'+path)
assert git('root','show',local+':'+path)==events
s=fold(events.splitlines(keepends=True),core_reducers())
a=current_attempt(s)
assert a and not a.closed and latest_managed_pre_push(a) is None and not a.executions
assert git('root','rev-parse','fixture-900002')==git('fixture-remote','rev-parse','trunk')
print('Dev',s.domains['lifecycle'].workflow_state.state_id,'child log identical',hashlib.sha256(events).hexdigest(),'attempt',a.started.attempt,'generation',a.generation,'executions',len(a.executions),'unchanged branch')
