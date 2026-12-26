from pathlib import Path
import json,rfc8785,subprocess,sys
from aitm_core.machine.child_pickup import ChildPlan
root=Path(sys.argv[1])
git=lambda *a:subprocess.check_output(['git','-C',root/'case/fixture-planning',*a])
commit='55c74cc3848c00fcf99b7d7c00381ab5c4ea27fe'
entries=[json.loads(git('show',commit+':'+p))['intent']['source'] for p in git('ls-tree','-r','--name-only',commit).decode().splitlines() if p.endswith('/graduated.json')]
entry,=[x for x in entries if x.get('kind')=='plan-entry']
parent=json.loads((root/'leaf/parent.md').read_text().splitlines()[1])
raw=(root/'leaf/docs/plan.md').read_text()
i=raw.index('Disconnected JIT')
obj=dict(entry=entry,parent_generation=1,coverage=['.aitm/stories/9000/900002/plan/current.md','tools/board_sync','tests','aitm-workflow.toml','aitm.user.toml'],proposed=parent['decomposition']['first'],checklist=raw[i:].strip())
data=rfc8785.dumps(obj)
m=ChildPlan.model_validate_json(data)
assert data==rfc8785.dumps(m.model_dump(mode='json',exclude_unset=True))
(root/'canonical/docs/plan.md').write_bytes(raw[:i].encode()+data+b'\n')
