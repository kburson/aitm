"""Simulated external data, independent read-only process with fresh signature."""
import sys,json,subprocess
from pathlib import Path
sys.path.append(str(Path(__file__).parent))
from read import sign,digest,records,page,answer
def git(r,*a):return subprocess.check_output(['git','-C',r,*a],text=True).strip()
def pr(d,n):
 # Fixture provider projects the one synthetic PR from the draft and native parent link.
 draft=json.loads(Path('fixture-draft.json').read_bytes())
 ci=json.loads(Path('ci.json').read_bytes())
 assert draft['synthetic'] and draft['store']==d['installation'] and draft['story']==ci['story']==900002 and draft['number']==ci['pr']==910002
 assert records().execute('select * from links').fetchall()==[(900001,900002)]
 assert n in (900001,900002)
 assert git('fixture-remote','rev-parse',draft['target'])==ci['tested']==json.loads(Path('merge.claim').read_bytes())['intent']['desired']
 assert git('fixture-remote','show','-s','--format=%P',ci['tested'])==draft['base']+' '+ci['head']
 return dict(number=draft['number'],repository=dict(databaseId=d['repository_id']))
def observe(d,op,r):
 if r[0]=='terminal-audit':
  from native_facts import tip,life,blob,CloseReceipt,_close_path,verify_manifest,Scope,terminal
  _,t,n,origin,pin=r
  assert origin==op and t==tip() and life(t,n).workflow_state.terminal
  receipt=CloseReceipt.model_validate_json(blob(t,_close_path(n,op)))
  assert receipt.story==n and receipt.operation==op and receipt.workflow==life(t,n).workflow_state and receipt.housekeeping==pin
  m=verify_manifest(lambda p:blob(t,p),n,op,pin,d['workflow'],d['policy'])
  assert len(m['slots'])==14
  terminal(records(),d,t,Scope(**m['scope']),op,True)
  assert tip()==t
  return [t,n,op,pin]
 if r[0]=='refine':
  from snapshot import life,tip
  _,t,n=r
  row=life(t,n)
  e=row.estimates['refine']
  assert t==tip() and row.workflow_state.state_id=='review'
  return [t,n,e.size,e.agent_hours,e.basis]
 if r[0] in ('terminal-ready','native'):
  from native_facts import answer as native
  return native(d,op,r)
 result=answer(d,op,r)
 if r[0]=='graphql' and r[1]['variables']['number'] in (900001,900002):
  issue=result['data']['repository']['issue']
  field,=[f['id'] for f in d['fields'] if f['key']=='linked-pr']
  item,=issue['projectItems']['nodes']
  rows=item['fieldValues']['nodes']
  assert field not in [x['field']['id'] for x in rows]
  rows.append(dict(field=dict(id=field),pullRequests=page([pr(d,issue['number'])])))
  item['fieldValues']=page(rows)
 return result
if __name__=='__main__':
 d,op,r,nonce=json.load(sys.stdin)
 v=observe(d,op,r)
 pin=digest(['read',digest([d,op,d['reader'],r,nonce]),v])
 print(json.dumps([v,sign('read',pin)]))
