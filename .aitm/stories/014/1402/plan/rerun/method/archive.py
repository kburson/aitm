import json,sys,os,hashlib
from pathlib import Path
k,n=sys.argv[1:];S=Path(os.environ['S']);D=Path(os.environ['D'])
r=S/("design" if k=="design" else "plan")/"reviews"/f'1402-{k}-xpr-20261225T0845Z-a'
x=json.loads((D/f'{k}-{n}.json').read_text())
assert not x.get('is_error') and x['session_id']==(D/f'{k}.id').read_text().strip()
assert x['result']==x['text']
print(x['modelUsage'],x['result'])
(r/f'reviewer-response-{n}.md').write_text(x['result'])
meta={a:x.get(a) for a in ['modelUsage','duration_ms','duration_api_ms','stopReason','num_turns','usage','total_cost_usd','subtype']}
meta.update(story=1402,level='xpr',round=int(n),reviewer=r.name,author='Codex-1402',assurance='declared-manual',harness='grok 1.0.112',requested_model='grok-4.7',requested_effort='high',effort_confirmation='CLI option, no separate attestation',tools='disabled',response_sha256=hashlib.sha256(x['result'].encode()).hexdigest(),request_sha256=hashlib.sha256((r/f'request-{n}.md').read_bytes()).hexdigest())
(r/f'run-{n}.json').write_text(json.dumps(meta,indent=2)+'\n')
