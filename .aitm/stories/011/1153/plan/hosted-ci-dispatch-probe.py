"""Enrol a disposable recording cycle before retrying one exact hosted CI job."""
import json
import subprocess
from datetime import datetime
from pathlib import Path
from time import monotonic, sleep
from uuid import UUID

from aitm_usage.effort.delivery_capture import DeliveryRecorder, DeliveryScope, verify_bundle

root = Path(__file__).parent
head = (root / 'final-code').read_text().strip()
output = root / 'hosted-dispatch'
output.mkdir(exist_ok=True)
database = output / 'observer.sqlite'
store = DeliveryRecorder(database)
scope = DeliveryScope(UUID(int=1006), 1153, UUID(int=105))
target = 48570840067
repository = 1450406435

def gh(*args):
    return subprocess.check_output(['gh', *args], text=True)

def observe_run():
    run = json.loads(gh('api', f'repos/kburson/aitm/actions/runs/{target}'))
    assert run['head_sha'] == head and run['id'] == target and run['repository']['id'] == repository
    assert run['workflow_id'] == 412848571
    return run

resume = database.exists()
current = observe_run()
if not resume:
    assert current['run_attempt'] == 1 and current['status'] == 'completed'
    store.append(scope, 'enroll', 'observer', 'enroll', children=[])
    store.append(scope, 'active', 'observer', 'phase', phase='active', source='fixture:provider-observer')
identity = 'retry-python'
source = f'actions:{repository}:{target}:2:{head}'
if not resume:
    started = store.append(scope, 'dispatch', 'observer', 'work-start',
                           operation=identity, role='ci', source=source)
    assert started.created
    (output / 'pre-dispatch.json').write_text(json.dumps(started.record, indent=2)+'\n')
    print('Committed provider launch binding before dispatch', flush=True)
    subprocess.run(['gh','run','rerun',str(target),'-R','kburson/aitm','--failed'],check=True)
else:
    assert store.status(scope)['pending_work'] == [identity]

end = monotonic() + 165
while monotonic() < end:
    current = observe_run()
    if current['run_attempt'] == 2:
        jobs = json.loads(gh('api',f'repos/kburson/aitm/actions/runs/{target}/attempts/2/jobs'))['jobs']
        found = [job for job in jobs if job['name'] == 'python']
        if found and found[0]['status']=='completed':
            job, = found
            assert job['run_attempt']==2 and job['run_id']==target and job['head_sha']==head
            observed = {k:job[k] for k in ('id','run_id','run_attempt','head_sha','started_at','completed_at','conclusion','html_url')}
            observed['job_duration_ms'] = int((datetime.fromisoformat(job['completed_at'])-
                                               datetime.fromisoformat(job['started_at'])).total_seconds()*1000)
            observed['launch_intent_source']=source
            assert observed['job_duration_ms'] >= 0
            store.append(scope,'observed','observer','work-end',operation=identity,
                         outcome='exited',exit_code=0 if job['conclusion']=='success' else 1)
            store.append(scope,'done','observer','done',source='fixture:provider-observation-complete',children=[])
            mark=store.checkpoint(scope)
            artifact=store.bundle(scope)
            assert len(verify_bundle(artifact,mark))==5
            (output/'receipt.json').write_text(json.dumps(observed,indent=2)+'\n')
            (output/'bundle.json').write_bytes(artifact)
            (output/'checkpoint.json').write_text(json.dumps(mark,sort_keys=True,separators=(',',':')))
            print(json.dumps(observed,indent=2),flush=True)
            break
    elif current['run_attempt'] != 1:
        raise RuntimeError('observed a competing attempt')
    sleep(12)
else:
    print('Bound provider effect remains pending for independent readback',flush=True)
    raise SystemExit(3)
