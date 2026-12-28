from pathlib import Path
import sys,json
windows=set()
for a in 'ab':
 p=Path(sys.argv[1]+'-'+a+'-3.log')
 text=p.read_text()
 assert 'crash exit 75' in text and 'original inputs unchanged' in text
 rows=[json.loads(l) for l in text.splitlines() if l.startswith('{')]
 starts=[r for r in rows if 'pid' in r]
 assert len(starts)==len({r['pid'] for r in starts})==8
 assert len({r['owner_digest'] for r in starts})==1
 assert len({r['window'] for r in starts[1:]})==1
 windows.update(r['window'] for r in starts)
 audits=[r for r in rows if 'audit' in r]
 correct,crash,recover,replay=audits
 assert correct['claims']==[] and correct['sends']==0
 assert len(crash['claims'])==crash['sends']==1
 assert crash['claims']==recover['claims']==replay['claims']
 assert crash['cell']==recover['cell']==replay['cell']
 assert recover['tip']==replay['tip']!=crash['tip']
 assert recover['evidence']==replay['evidence'] and recover['evidence']
 held=[r['phase'] for r in rows if r.get('result')=='hold']
 assert held==['drift','ambiguous','missing','competitor']
 restored,again=[r for r in rows if r.get('result')=='verified' and r['phase']!='correct']
 assert restored['reads'][0][0]==crash['tip'] and restored['reads'][-1][0]==recover['tip']
 assert all(v[1:]==['backlog',crash['cell'][2]] for v in restored['reads']+again['reads'])
 print(a,'one durable claim, one SET, death before reply, fresh pre/post publication reads, stable repeat, zero claims and sends on correct copy')
assert len(windows)==4
import subprocess,hashlib
for a in 'ab':
 root=Path(sys.argv[1]+'-'+a+'-3')
 for x in ['correct','repair']:
  data=subprocess.check_output(['git','-C',root/x/'git','show','proof:.aitm/stories/000/2/evidence/housekeeping/status-repair.json'])
  assert hashlib.sha256(data).hexdigest() in root.with_suffix('.log').read_text()
  record=json.loads(data)
  assert record['claimed']==(x=='repair') and record['before']['owner']==record['observed']['owner']
  assert record['before']['option']==('dev' if x=='repair' else 'backlog') and record['observed']['option']=='backlog'
  (Path('lab/m3')/f'{a}-{x}.json').write_bytes(data)
