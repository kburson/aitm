import hashlib,os,rfc8785,tomllib,json
from pathlib import Path
from aitm_core.migration.prepare import _configuration
p=json.loads(json.load(open('../proposal.json'))['evidence'][0]);h=lambda b:hashlib.sha256(b).hexdigest()
assert p['expected_tip']==os.environ['pin'] and p['code_revision']==os.environ['code'] and p['authority']=='proposal'
f=Path('aitm.user.toml');s=p['configuration']['store']
raw=f.read_bytes()+b'\n[store.legacy_root]\n'+''.join(k+' = '+json.dumps(v)+'\n' for k,v in s['legacy_root'].items()).encode()
assert _configuration(raw).model_dump(mode='json',by_alias=True)==p['configuration']
d=h(b'aitm.policy-selection/v1\x00aitm.user.toml\x00'+raw);w=h(Path('aitm-workflow.toml').read_bytes())
pin='read-only-'+h(Path('../history.json').read_bytes())
assert pin in p['deviations']
a=rfc8785.dumps(dict(schema='aitm.history-approval/v1',store_uuid=s['uuid'],code_repository=s['code_repository'],planning_repository=s['repository'],code_ref='refs/heads/trunk',planning_ref=p['planning_ref'],root=p['legacy_root'],tip=p['expected_tip'],adapter=p['adapter'],declaration=d,workflow=w,pin=pin))
Path('aitm-history-approval.json').write_bytes(a);f.write_bytes(raw);print('approval',h(a),'selection',d,'workflow',w)
