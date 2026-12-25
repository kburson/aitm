from pathlib import Path
import json,hashlib,os
p=Path(os.environ['S'])/'plan/rerun/reports'
p.mkdir(exist_ok=True)
for src in Path('s1-a-1').glob('*.1'):
 data=src.read_bytes()
 r=json.loads(data)
 r['evidence'][0]=json.loads(r['evidence'][0])
 out=p/(src.stem+'.json')
 out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
 a=json.loads(out.read_bytes())
 a['evidence'][0]=json.dumps(a['evidence'][0],ensure_ascii=False,indent=2)
 assert json.dumps(a,ensure_ascii=False,separators=(',',':')).encode()+b'\n'==data
 print(out.name,hashlib.sha256(data).hexdigest(),hashlib.sha256(out.read_bytes()).hexdigest())
