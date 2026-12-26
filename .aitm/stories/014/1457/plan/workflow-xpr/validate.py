from pathlib import Path
from hashlib import sha256
import json
from aitm_core.reviews.portable import reconstruct_bundle
from aitm_core.reviews.policy import ReviewPolicy,validate_review
from aitm_core.reviews.topology import Participant,IdentityMapping,IdentityBinding
def sha(p):return sha256(p.read_bytes()).hexdigest()
def check(doc,r,number):
 ns=f'story-{number}'
 rec=reconstruct_bundle(r/'portable')
 binding=tuple(IdentityBinding(Participant(ns,s,p),s,p) for s,p in [('Codex-1457','openai'),(r.name,'xai')])
 v=validate_review(rec,ReviewPolicy(('declared-manual',),IdentityMapping('Direct CLI aliases',binding)))
 assert rec.final_bytes==doc.read_bytes()
 assert rec.manifest.final_digest=='sha256:'+sha(doc)
 runs=sorted(r.glob('run-*.json'))
 for p in runs:
  j=json.loads(p.read_text());i=j['round']
  assert j['response_sha256']==sha(r/f'reviewer-response-{i}.md') and j['request_sha256']==sha(r/f'request-{i}.md')
  assert j['requested_model']=='grok-4.7' and j['requested_effort']=='high' and 'grok-4.7-build' in j['modelUsage']
 assert sha(doc) in (r/f'reviewer-response-{len(runs)}.md').read_text()
 print(doc,len(runs),v.assurance,sha(doc))
base=Path('plan/workflow-xpr')
for role in ['design','plan']:
 check(Path(role)/'workflow.md',base/role,1457)
 check(base/'subject'/'docs'/(role+'.md'),base/'subject'/'reviews'/role,900001)
check(base/'subject/leaf/docs/design.md',base/'subject/leaf/reviews/design',900002)
if (base/'results').exists():check(Path('plan/workflow-results.md'),base/'results',1457)
