from pathlib import Path
import json,hashlib,sys
from aitm_core.reviews.portable import reconstruct_bundle
from aitm_core.reviews.policy import ReviewPolicy,validate_review
from aitm_core.reviews.topology import Participant,IdentityMapping,IdentityBinding
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for k in ['design','plan','results']:
 r=Path('reviews')/k
 ns='story-1457' if k=='results' else 'story-900001'
 doc=Path('results.md') if k=='results' else Path('docs')/(k+'.md')
 rec=reconstruct_bundle(r/'portable')
 binding=tuple(IdentityBinding(Participant(ns,s,p),s,p) for s,p in [('Codex-1457','openai'),(k,'xai')])
 v=validate_review(rec,ReviewPolicy(('declared-manual',),IdentityMapping('Original direct CLI session aliases',binding)))
 assert rec.final_bytes==doc.read_bytes()
 assert rec.manifest.final_digest=='sha256:'+sha(doc)
 runs=sorted(r.glob('run-*.json'))
 for p in runs:
  j=json.loads(p.read_text());i=j['round']
  assert j['response_sha256']==sha(r/f'reviewer-response-{i}.md') and j['request_sha256']==sha(r/f'request-{i}.md')
  assert j['requested_model']=='grok-4.7' and j['requested_effort']=='high' and 'grok-4.7-build' in j['modelUsage']
 assert sha(doc) in (r/f'reviewer-response-{len(runs)}.md').read_text()
 print(k,len(runs),v.assurance,sha(doc))
assert Path('evidence/probe1.log').read_bytes()==Path('evidence/probe2.log').read_bytes()
