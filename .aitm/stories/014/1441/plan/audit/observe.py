"""Supply fresh scratch directory containing attempts, processes, plain.log and traced.log."""
import csv,sys
from collections import Counter
from pathlib import Path
d=Path(sys.argv[1])
reports=list((d/'processes').iterdir())
assert len(reports)==len((d/'attempts').read_text().splitlines())==34
assert all('1 passed' in (d/f'{name}.log').read_text() for name in ('plain','traced'))
seen=Counter()
for f in reports:
    pairs={tuple(v.split(' ',1)) for v in f.read_text().splitlines()}
    assert ('aitm_core.cli.app','main') in pairs
    seen.update(pairs)
assert ('aitm_core.providers.local','graduate_local') in seen
assert ('aitm_core.providers.local','resume') in seen
with Path(__file__).with_name('observations.csv').open('w') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow('trace module code_name observation processes provider outcome calls effects'.split())
    for (mod,name),n in sorted(seen.items()):
        w.writerow(['walk-traced',mod,name,'module entry' if name=='<module>' else 'code entry',n,'','','',''])
    for row in [
      ['walk-plain','','','unprofiled','','local','delivery and restart pass','',''],
      ['walk-traced','','','profiled',len(reports),'local','delivery and restart pass','',''],
      ['doctor','','','extension discovery','','GitHub','2 then 5 then 0 unbound','',''],
      ['deny','aitm_github.adoption','Terminal','assertions','','fake','held',0,0],
      ['allow','aitm_github.adoption','Terminal','assertions','','fake','retry at same key',2,1],
      ['fixture-entry','aitm_github.issuance','PlanEntryIssuer','retained audit','','synthetic','one child issue, replay unchanged','',1],
      ['fixture-project','','','board receipt','','synthetic','one child membership','',1]]:
        w.writerow(row)
print(len(reports),len(seen),sum(name=='<module>' for mod,name in seen))
# The synthetic results below require separate signed receipt verification.
# They are recorded manually in README.md and not inferred from CLI profiles.
