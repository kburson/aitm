"""Run after inventory.py. One file row and any explicitly scoped exceptions."""
import csv
from collections import Counter,defaultdict
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open() as stream:
        yield from csv.DictReader(stream)
index={row['path']:row for row in read('inventory.csv')}
ins=defaultdict(set)
outs=defaultdict(set)
for row in read('callers.csv'):
    a,b=row['caller'],row['callee']
    assert a in index
    if a!=b and b in index:
        ins[b].add(a)
        outs[a].add(b)
specs={
 'C1':('consolidate','low','registry identity and lazy timing','forwarder and patch points','before/after dependency improvement','imports.txt'),
 'C2':('consolidate','moderate','preserve exact digest acceptance and errors','different fields and grants','negative equivalence per field','authority.md'),
 'C3':('keep','high','exact owner and change','distinct captured authority','safe cross-writer isolation','duplicates.csv'),
 'C4':('unresolved','high','preserve import and existing behavior','test-only references insufficient','external caller and retirement confirmation','overlap.md')}
symbols={'cli/lifecycle':'WORKFLOW_BUILTINS','recovery':'_reopen_operation','reviews/activation':'_local_basis'}
core='packages/aitm-core/src/aitm_core/'
gh='packages/aitm-github/src/aitm_github/'
changes={core+k+'.py':('C1',v) for k,v in symbols.items()}
changes.update({gh+k+'.py':('C2','Permit.__post_init__') for k in ('provision','retire','local_ready')})
changes.update({core+'managed/'+k+'.py':('C3','authorize@'+ln) for k,ln in [('incarnations','513'),('provision','656')]})
changes.update({gh+'broker.py':('C4','proposal|retired|recover'),gh+'housekeeping.py':('C4','Projection|parse_table')})
changes[gh+'source.py']=('C2','_is_digest64 (proposed)')
assert changes.keys()<=index.keys()
contracts={'product':'shipped behavior or API','verification':'test or fixture coverage','workflow':'automation gate','tooling':'workspace automation','documentation':'reader guidance','generated-or-archive':'derived or pinned bytes','configuration-or-asset':'build or workspace input'}
with (root/'dispositions.csv').open('w') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow('path symbol purpose owner sampled_inbound callers targets trace contract risk confidence proposed contrary missing decision test_and_rollback'.split())
    for p,i in index.items():
        role=i['purpose']
        unknown=role=='product' and not any(index[x]['purpose']!='verification' for x in ins[p])
        sample='|'.join(sorted(ins[p])[:2]) or 'none indexed'
        if p==gh+'issuance.py':
            sample='#1437 issue_entry.py and pre/phase.py'
            unknown=False
        base=[role,i['area'],sample,len(ins[p]),len(outs[p])]
        w.writerow([p,'*',*base,'callers.csv by path',contracts[role],'unassessed','limited' if unknown else 'scope only','unresolved' if unknown else 'keep','no retirement proof','external use unknown','retain','README.md matrix and reversal'])
        if p in changes:
            key,sym=changes[p]
            action,risk,contract,against,gap,ref=specs[key]
            w.writerow([p,sym,*base,key+' '+ref,contract,risk,'limited' if key=='C4' else 'source',action,against,gap,'owner pending, retain','candidates.md '+key])
print(Counter(r['proposed'] for r in read('dispositions.csv') if r['symbol']=='*'))
