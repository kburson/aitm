from pathlib import Path
import json,os,hashlib,subprocess,sys
d=Path.cwd();s=Path(os.environ['S']);p=s/'plan/rerun'
def sha(b):return hashlib.sha256(b).hexdigest()
for f in (p/'reports').glob('*.json'):
 r=json.loads(f.read_bytes())
 r['evidence'][0]=json.dumps(r['evidence'][0],ensure_ascii=False,indent=2)
 raw=json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
 files=list(d.glob('s[123]-[ab]-1/'+f.stem+'.[12]'))
 assert len(files)==12 and all(x.read_bytes()==raw for x in files)
 print(f.stem,len(files),sha(raw))
for k in ['m1','m2','m3']:
 for f in (d/'lab'/k).iterdir():
  assert f.read_bytes()==(p/k/f.name).read_bytes(),f
assert (d/'stage').read_bytes()==(p/'m1/stage').read_bytes()
for k in ['design','plan','m1','m2','m3']:
 r=s/('design' if k=='design' else 'plan')/'reviews'/f'1402-{k}-xpr-20261225T0845Z-a'
 if not (r/'portable').exists():continue
 subprocess.run([str(d/'install/bin/python'),'-IB','-c',"""from aitm_core.reviews.portable import reconstruct_bundle
from aitm_core.reviews.policy import ReviewPolicy,validate_review
from aitm_core.reviews.topology import Participant,IdentityMapping,IdentityBinding
from pathlib import Path
import sys
r=Path(sys.argv[1])
v=reconstruct_bundle(r/'portable')
pairs=tuple(IdentityBinding(Participant('story-1402',a,b),a,b) for a,b in [('Codex-1402','openai'),(r.name,'xai')])
result=validate_review(v,ReviewPolicy(('declared-manual',),IdentityMapping('Direct session roles and CLI response metadata',pairs)))
assert v.manifest.final_digest in (r/'validation.txt').read_text()
print(r.name,result.assurance,v.manifest.final_digest)
""",str(r)],check=True)
for path in [p,s/'design/reviews',s/'plan/reviews']:
 for f in path.rglob('*'):
  if not f.is_file() or (path!=p and 'xpr-20261225T0845Z-a' not in str(f)):continue
  raw=f.read_bytes()
  for b in [b'\x2fUsers/',b'\x50RIVATE KEY',b'\x67ithub_pat_',b'\x67hp_']+[x.read_bytes().strip() for x in d.glob('*.id')]:
   assert b not in raw,f
print('driver identity and publication scan passed')
