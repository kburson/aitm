from pathlib import Path
import os,sys,json,hashlib,subprocess
from decimal import Decimal
s=Path(os.environ['S']);d=Path(os.environ['D'])
def sha(b):return hashlib.sha256(b).hexdigest()
def check(folder):
 for row in (folder/'SHA256SUMS').read_text().splitlines():
  h,f=row.split('  ',1)
  assert sha((folder/f).read_bytes())==h,f
  if 'committed' in sys.argv:assert subprocess.check_output(['git','-C',s,'show','HEAD:./'+str((folder/f).relative_to(s))])==(folder/f).read_bytes()
lines=['## Agent Cost','','| Participant | Duration ms | Cached input | New input | Output | Provider USD | Billed USD |','|---|---:|---:|---:|---:|---:|---:|','| Codex author and responder | unknown | unknown | unknown | unknown | unknown | unknown |']
ids=set(); totals=[0]*5
for k in 'design plan m1 m2 m3'.split():
 kind='design' if k=='design' else 'plan'
 r=s/kind/'reviews'/f'1402-{k}-xpr-20261225T0845Z-a'
 if not (r/'validation.txt').exists():continue
 f=s/kind/'rerun.md'
 if k.startswith('m'):
  f=s/'plan/rerun'/k/'packet.md';check(f.parent)
 check(r)
 expected=sha(f.read_bytes())
 assert expected in (r/'validation.txt').read_text()
 session=(d/f'{k}.id').read_text().strip()
 assert session not in ids
 ids.add(session)
 n=len(list(r.glob('run-*.json')))
 assert 1<=n<=20
 for i in range(1,n+1):
  x=json.loads((d/f'{k}-{i}.json').read_text());assert session==x['session_id'] and x['subtype']=='success'
  m=json.loads((r/f'run-{i}.json').read_text())
  req=(r/f'request-{i}.md').read_bytes()
  assert sha(req)==m['request_sha256'] and sha(x['result'].encode())==m['response_sha256']
  assert x['result']==(r/f'reviewer-response-{i}.md').read_text()
  subject=req.split(b'TARGET START\n',1)[1].split(b'TARGET END\n',1)[0]
  assert sha(subject) in req.splitlines()[0].decode()
  if i==n:assert subject==f.read_bytes() and expected in x['result'] and 'ACCEPT' in x['result']
  assert list(x['modelUsage'])==['grok-4.7-build'] and x['usage']==m['usage']
  u=x['usage']
  row=[x['duration_ms'],u['cacheReadTokens'],u['inputTokens'],u['outputTokens'],Decimal(str(x['total_cost_usd']))]
  totals=[a+b for a,b in zip(totals,row)]
  lines.append('| Grok 4.7 High '+k+' round '+str(i)+' | '+' | '.join(map(str,row))+' | unknown |')
 print(k,n,expected)
lines+=['| Known subtotal | '+' | '.join(map(str,totals))+' | unknown |','','Provider-reported new input excludes separately counted cache reads. Output includes reasoning. Durations may overlap. Exact active engagement, Codex usage and billing are unknown.']
print('\n'.join(lines))
