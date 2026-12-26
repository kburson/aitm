import os,json,sys
from pathlib import Path
from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0,entry_reserved
from aitm_core.graduation import completed_record,GraduationConflict
from aitm_core.models.plan_entry import PlanEntrySource
from aitm_core.store.objects import Repository
from aitm_core.migration.apply import CutoverReceipt
here=Path(__file__).parent; pin=os.environ['pin']
os.chdir(here/"A")
repo=Repository(Path.cwd(),'refs/heads/planning')
tip=repo.tip()
name='.aitm/migration-receipt.json'
rec=CutoverReceipt.model_validate_json(repo.read_blobs(tip.tree,(name,))[name])
assert rec.input_tip==pin
mapped=map_v0(inventory_v0(rec.input_tip,reader=repo))
assert len(mapped.blockers)==52
def probe(k,p):
 source=PlanEntrySource(parent=p,entry_key=k,design_digest='a'*64,plan_digest='b'*64,entry_digest='c'*64,descriptor={'title':'Synthetic duplicate challenge','scope':'No issuer'})
 try:v=completed_record(repo,tip,source)
 except GraduationConflict as e:
  assert str(e)=='Legacy plan-entry issuance requires explicit reconciliation.'
  return 'reserved'
 assert v is None
 return 'unused'
keys=json.loads((here/'keys.json').read_bytes());assert len(keys)==len(set(keys))==52
assert all(entry_reserved(mapped,1456,k) for k in keys)
for k in keys[int(sys.argv[1])::4]:
 assert probe(k,1456)=='reserved'
 print(keys.index(k),'reserved',flush=True)
if sys.argv[1]=='0':assert probe('unused-control-1456',1456)=='unused';print('unused control accepted')
assert tip==repo.tip()
