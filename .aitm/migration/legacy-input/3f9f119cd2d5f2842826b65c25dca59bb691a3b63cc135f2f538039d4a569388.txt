import sys,json,hashlib
from pathlib import Path
prefix=sys.argv[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):
 return [json.loads(l) for l in p.read_text().splitlines() if l.startswith('{')]
def census(p):
 return p.read_text().split('\n',1)[1].split('\nreal')[0]
seen=set()
for trial in 'ab':
 root=Path(prefix+'-'+trial+'-2')/'fixture'
 assert census(Path(prefix+'-'+trial+'-1.log'))==census(Path('s1-a-1.log'))
 log=Path(prefix+'-'+trial+'-2.log')
 values=rows(log)
 assert [v['phase'] for v in values]=='send hidden duplicate recover substituted stale missing incomplete writer self digest accepted recheck'.split()
 send,hidden,duplicate,recover=values[:4]
 assert len({v['pid'] for v in values[:4]})==4
 assert all([v['counts'][k] for k in ('claims','requests','issues')]==[1,1,1] for v in values[:4])
 assert all(v['binding']==send['binding'] for v in values[:4])
 receipt=json.loads((root/'receipt').read_bytes())
 b=receipt['grant']['binding']
 assert b==json.loads((root/'binding').read_bytes())
 assert b['publication']==recover['after'] and b['issue']==1 and b['operation'] not in seen
 assert b['operation'] in log.read_text()
 seen.add(b['operation'])
 reader=values[4:]
 assert all(v['tip']==b['publication'] and v['binding']==sha((root/'binding').read_bytes()) and v['pending']==(v['phase']!='accepted') and v['writes']==0 and v['evidence_unchanged'] for v in reader)
 assert sum(v['queries'] for v in reader)==6
 print(trial,'M1 equal, M2 one POST, six queries, one current acceptance, no reader writes')
 for f in ('binding','receipt','board'):
  (Path('lab')/('m'+prefix[1])/f'{trial}-{f}.json').write_bytes((root/f).read_bytes())
