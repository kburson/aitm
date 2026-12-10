"""Read exact GitHub Actions metadata and installed Core fixture proof."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from datetime import datetime

ROOT=Path(__file__).parent
final=(ROOT/'final-code').read_text().strip()
repo='kburson/aitm'
def data(*args):
    return json.loads(subprocess.check_output(['gh',*args]))
native=data('pr','view','1152','-R',repo,'--json','headRefOid,baseRefOid,isDraft')
assert native['headRefOid']==final and native['isDraft']
def read_ci(run_id,expected_sha):
    run=data('api',f'repos/{repo}/actions/runs/{run_id}')
    assert run['id']==run_id and run['head_sha']==expected_sha
    assert run['event']=='pull_request' and run['head_branch']=='codex/1151-managed-delivery-capture'
    assert any(pr['number']==1152 and pr['head']['sha']==expected_sha
               and pr['base']['sha']==native['baseRefOid'] for pr in run['pull_requests'])
    attempt=run['run_attempt']
    jobs=data('api',f'repos/{repo}/actions/runs/{run_id}/attempts/{attempt}/jobs')['jobs']
    matches=[job for job in jobs if job['name']=='file-checks']
    assert len(matches)==1
    job=matches[0]
    assert job['run_id']==run_id and job['run_attempt']==attempt and job['head_sha']==expected_sha
    assert job['status']=='completed' and job['started_at'] and job['completed_at']
    ms=int((datetime.fromisoformat(job['completed_at'])-datetime.fromisoformat(job['started_at'])).total_seconds()*1000)
    assert ms>=0
    return {
        'repository_id':run['repository']['id'],'workflow_id':run['workflow_id'],
        'head_sha':expected_sha,'run_id':run_id,'run_attempt':attempt,'job_id':job['id'],
        'pull_request':1152,'started_at':job['started_at'],'completed_at':job['completed_at'],
        'duration_ms':ms,'conclusion':job['conclusion'],'url':job['html_url'],
    }
runs=data('run','list','-R',repo,'--commit',final,'--limit','20','--json','databaseId,headSha,status,workflowName')
selected=[row for row in runs if row['workflowName']=='CI' and row['headSha']==final]
assert len(selected)==1
ci=read_ci(selected[0]['databaseId'],final)
assert ci==read_ci(selected[0]['databaseId'],final)
try:
    read_ci(48569574589,final)
except AssertionError:
    rejected_stale=True
else:
    raise AssertionError('accepted earlier candidate')
base=Path('/tmp/aitm-1141-wave/1144')
fixture=base/'core-trunk-tmp/test_installed_configured_host0/work'
def git(*args):
    return subprocess.check_output(['git','-C',str(fixture),*args])
pin=git('rev-parse','records').strip().decode()
journal=git('show',f'{pin}:.aitm/stories/000/16/events.jsonl')
digest=sha256()
phases=[]
events=Counter()
for seq,raw in enumerate(journal.splitlines(keepends=True),1):
    event=json.loads(raw)
    assert event['v']==1 and event['sequence']==seq and event['prior_log_digest']==digest.hexdigest()
    digest.update(raw)
    events[event['type']]+=1
    if event['type']=='core.state.changed':
        phases.append(event['data']['to']['state_id'])
assert phases[-1]=='done' and 'dev' in phases
stage=[row for row in map(json.loads,(base/'core-trunk.jsonl').read_text().splitlines()) if row['kind']=='pytest']
assert any(row['stage']=='call' and row['result']=='passed' for row in stage)
receipt={
    'verdict':'supported for source observability; Hold for prospectively enrolled same-story qualification',
    'hosted_ci':ci, 'earlier_candidate_rejected':rejected_stale,
    'installed_core_fixture':{'planning_tip':pin,'journal_sha256':digest.hexdigest(),
        'source_commit':'e7fd060643959d3f86a1784ee579731e20e9ddfd',
        'state_transitions':phases,'counts':dict(sorted(events.items())),
        'test_call_passed':True,
        'test':'test_installed_configured_hosted_rework_and_closeout'},
    'scope_limit':'The installed fixture story and PR CI are separate authorities. No trusted prelaunch link to one pilot cycle or production signed Done was established.'
}
(ROOT/'provider-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
