import os,hashlib,json,sys,difflib
from pathlib import Path
from aitm_core.reviews.portable import reconstruct_bundle
from aitm_core.reviews.policy import ReviewPolicy,validate_review
from aitm_core.reviews.topology import Participant,IdentityMapping,IdentityBinding
s=Path(os.environ['S']);k=sys.argv[1];r=s/("design" if k=="design" else "plan")/"reviews"/f'1402-{k}-xpr-20261225T0845Z-a';b=r/'portable';b.mkdir(exist_ok=True)
f=s/k/'rerun.md' if k in ('design','plan') else s/'plan'/'rerun'/k/'packet.md';path=str(f.relative_to(os.environ['P'])); n=len(list(r.glob('request-*.md')))
inputs=[(r/f'request-{i}.md').read_text().split('TARGET START\n')[1].split('TARGET END\n')[0] for i in range(1,n+1)]+[f.read_text()]
def digest(t):return 'sha256:'+hashlib.sha256(t.encode()).hexdigest()
def write(name,header,body):
 (b/name).write_text('---\n'+''.join(key+': '+json.dumps(v)+'\n' for key,v in dict(story=1402,level='xpr',artifact_path=path,**header).items())+'---\n'+body)
def patch(i,old,new):
 h=f'diff --git a/{path} b/{path}\n'+('' if i else 'new file mode 100644\n')
 (b/f'patch-{i:03}.diff').write_text(h+''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),('a/'+path if i else '/dev/null'),'b/'+path)) if old!=new else '')
patch(0,'',inputs[0])
write('review-manifest.md',dict(schema='aitm.review-manifest/v0',authority_assurance='declared-manual',session_identity_kind='story-1402',rounds=n,outcome='exhausted',base_digest=digest(inputs[0]),final_digest=digest(inputs[-1]),author_session='Codex-1402',reviewer_session=r.name),'Direct session aliases. Original exchanges and CLI selection are in the parent folder. Decisions normalized from the explicit verdicts.\n')
bindings=[]
for i in range(1,n+1):
 patch(i,inputs[i-1],inputs[i])
 ids=sys.argv[i+1].split(',') if i<n else []
 for role,session,provider,host,model,effort in [('reviewer',r.name,'xai','grok','grok-4.7','high'),('author','Codex-1402','openai','codex','GPT-6','unknown')]:
  if i==1:bindings.append(IdentityBinding(Participant('story-1402',session,provider),session,provider))
  name=f'{role}-response-{i}.md';body=(r/name).read_text()
  a=dict(schema='aitm.review-response/v0',role=role,round=i,agent=dict(provider=provider,host=host,model_id=model,effort=effort))
  a[role+'_session']=session
  if role=='reviewer':
   if i==n:assert digest(inputs[-1])[7:] in body and 'ACCEPT' in body.upper()
   a.update(artifact_digest=digest(inputs[i-1]),finding_ids=ids)
   body='## Decision\n\n'+('accepted' if i==n else 'revisions-requested')+'\n\n## Original response\n\n'+body.replace('## Decision', '## Original decision')
  else:a.update(artifact_digest=digest(inputs[i]),answered_finding_ids=ids,patch=f'patch-{i:03}.diff')
  write(name,a,body)
record=reconstruct_bundle(b)
assert record.final_bytes==f.read_bytes()
print(k,validate_review(record,ReviewPolicy(('declared-manual',),IdentityMapping('Direct session roles and CLI response metadata',tuple(bindings)))).assurance,record.manifest.final_digest)
