import json,sys,datetime,hashlib
from pathlib import Path
from aitm_core.models.source_review import SourceReviewRecord
n=sys.argv[1]
e=Path('evidence')
r=Path('reviews/source')
i=Path('case/review')
i.mkdir(exist_ok=False)
ci=json.loads((e/'ci.json').read_bytes())
test=json.loads((e/'test.json').read_bytes())
assert test['source']==dict(commit=ci['head'],tree=ci['tree']) and test['result']=='passed'
author=dict(namespace='story-900002',session='Codex-1457',provider='openai')
reviewer=dict(namespace='story-900002',session='fixture-XPR-1457',provider='xai')
response=(r/f'reviewer-response-{n}.md').read_bytes()
assert all(x in response.decode() for x in ('ACCEPT',ci['head'],ci['tree'],'END-1457-'+ci['head']))
(i/'response.md').write_bytes(response)
identity='fixture-XPR-1457'
source=dict(kind='code',repository='kburson/aitm',scope='refs/heads/trunk',base=ci['base'],head=ci['head'],tree=ci['tree'],input_manifest=test['capture_manifest'])
record=dict(schema='aitm.source-review/v1',record_id=identity,story=900002,attempt='offline-1457-1',generation=2,implementations=[author],source=source,reviewer=dict(participant=reviewer,host='grok',model='grok-4.7',effort='high',provenance='Direct CLI reviewer with declared manual binding in isolated fixture'),reviewed_at=(r/f'end-{n}.txt').read_text().strip(),verdict='pass',findings=[],assurance='declared-manual',adapter_version='direct-manual-1',responses=[dict(path='response.md',digest=hashlib.sha256(response).hexdigest())])
raw=json.dumps(record,indent=2)+'\n'
SourceReviewRecord.model_validate_json(raw)
(i/'record.json').write_text(raw)
(i/'identities.json').write_text(json.dumps(dict(evidence='Direct manual provider sessions with source XPR collateral under #1457',bindings=[dict(participant=p,session_id=p['session'],provider_family=p['provider']) for p in (author,reviewer)]),indent=2)+'\n')
