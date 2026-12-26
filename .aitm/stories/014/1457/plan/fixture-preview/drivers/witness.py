"""Fresh-process read-only observation of local Git, board and PR inputs."""
import sys,subprocess,json,time,hashlib
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from snapshot import git,life,blob,tip
from read import sign,records
req=json.load(sys.stdin)
kind,data,nonce=req
def code(r,ref):return subprocess.check_output(['git','-C',r,'rev-parse',ref],text=True).strip()
def sha(b):return hashlib.sha256(b).hexdigest()
t=tip()
c=life(t,900002)
p=life(t,900001)
db=records()
assert list(p.relationships.children)==[900002] and c.relationships.parent==900001
assert db.execute('select * from links').fetchall()==[(900001,900002)]
assert sha(blob(t,c.accepted_documents['plan'].path))=='e91afb45452f0c3ea20119753dfca40c59d1341fad5dbb65b1dfd80df7029988'
assert sha(blob(t,p.accepted_documents['plan'].path))=='91a7df5c5b27c74485b87d621abb412aa8e24e352752c340a4a3d248e221b719'
branch='refs/heads/fixture-900002'
target='refs/heads/trunk'
base='8620726aa297177c963ebdc5da6d9f9e75466b2d'
head=code('root',branch)
tree=code('root',branch+'^{tree}')
draft=json.loads(Path('fixture-draft.json').read_text())
assert draft['synthetic'] and draft['base']==base and draft['branch']==branch and draft['number']==910002
assert draft['store']==json.loads(blob(t,'.aitm/store.json'))['store_uuid']
facts=dict(tip=t,head=head,tree=tree,parent=p.workflow_state.state_id,child=c.workflow_state.state_id)
if kind=='test':
 assert data==900002 and facts['child']==facts['parent']=='dev'
 assert code('fixture-remote',target)==base and code('root','HEAD')==head
 assert [json.loads(v)['name'] for v, in db.execute('select data from facts order by item')]==['Dev','Dev']
elif kind in ('promote','review.pass','candidate','deliver','merge-read','signoff','evidence.reconcile'):
 ci=json.loads(Path('ci.json').read_text())
 assert ci['story']==900002 and ci['pr']==draft['number'] and ci['simulated']
 assert ci['base']==base and ci['head']==head and ci['tree']==tree and ci['code']==0
 assert code('fixture-remote',branch)==head
 tested=code('fixture-remote','refs/pull/910002/merge')
 assert ci['tested']==tested and code('fixture-remote',tested+'^{tree}')==tree
 assert subprocess.check_output(['git','-C','fixture-remote','show','-s','--format=%P',tested],text=True).strip()==base+' '+head
 for k in ('stdout','stderr'):assert ci[k]==sha(Path('ci-'+k+'.log').read_bytes())
 assert b'19 run, 0 skipped' in Path('ci-stdout.log').read_bytes()
 merged=kind in ('deliver','merge-read','signoff','evidence.reconcile')
 assert code('fixture-remote',target)==(tested if merged else base)
 facts.update(tested=tested,ci=sha(Path('ci.json').read_bytes()),number=ci['pr'])
 if merged:
  rows=[json.loads(v) for v in blob(t,'.aitm/stories/9000/900002/events.jsonl').splitlines()]
  activations=[r for r in rows if r['type'] in ('core.review.activated','core.review.invalidated')]
  assert activations and activations[-1]['type']=='core.review.activated'
  record=json.loads(Path('review/record.json').read_text())
  assert record['record_id']==activations[-1]['data']['review_id']
  assert record['verdict']=='pass' and record['source']['head']==head and record['source']['tree']==tree and record['source']['base']==base
  response=Path('review/response.md').read_bytes()
  assert record['responses'][0]['digest']==sha(response) and head.encode() in response and tree.encode() in response
  facts.update(review=sha(Path('review/record.json').read_bytes()),merge=sha(Path('merge.claim').read_bytes()))
else:raise ValueError(kind)
assert tip()==t
proof=json.dumps([req,facts,int(time.time())],sort_keys=True)
print(json.dumps([proof,sign('read',proof)]))
