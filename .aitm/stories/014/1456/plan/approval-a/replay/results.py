from pathlib import Path
import json,subprocess,hashlib,os
h=lambda b:hashlib.sha256(b).hexdigest()
def git(path,*a):return subprocess.check_output(['git','-C',path,*a])
def oid(p,r):return git(p,'rev-parse',r).decode().strip()
def index(folder,rev):
 rows=git(folder,'ls-tree','-rz',rev).split(b'\0')
 files={}
 proc=subprocess.Popen(['git','-C',folder,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
 for r in rows:
  if not r:continue
  meta,name=r.split(b'\t',1);mode,typ,obj=meta.split()
  assert typ==b'blob'
  proc.stdin.write(obj+b'\n');proc.stdin.flush()
  obj2,t,size=proc.stdout.readline().split();assert obj2==obj and t==typ
  raw=proc.stdout.read(int(size));assert len(raw)==int(size) and proc.stdout.read(1)==b'\n'
  files[name.decode()]=(mode.decode(),h(raw))
 proc.stdin.close();assert proc.wait()==0
 return files
def doc(p):return json.loads(Path(p+'.json').read_bytes())
def evidence(p):return json.loads(doc(p)['evidence'][0])
pin=os.environ['pin']
def parse(f):return json.loads(Path(f).read_bytes())
def ev(f):return json.loads(parse(f)['evidence'][0])
assert Path('A.preview').read_bytes()==Path('B.preview').read_bytes()
x=ev('A.preview');assert x['input_tip']==pin and x['predicted_output']['file_hashes']
print('prediction',h(Path('A.preview').read_bytes()),x['predicted_output']['payload_tree_hash'])
links=parse('links.json')
original=index('restore.git',pin)
for r in 'AB':
 a=ev(r+'.apply');land=a['landed']
 assert oid(r,'planning')==land==oid(r+'.git','planning')
 assert git(r,'show','-s','--format=%P',land).decode().strip()==pin
 assert parse(r+'.apply')['publication']==('verified' if r=='A' else 'pending')
 assert not a['replayed']
 for f in [r+'.replay']+(['B.resume'] if r=='B' else []):
  z=ev(f)
  assert z['replayed'] and parse(f)['publication']=='verified' and parse(f)['operation_id']==parse(r+'.apply')['operation_id']
  assert (z['landed'],z['tree'],z['payload_tree_hash'])==(land,a['tree'],x['predicted_output']['payload_tree_hash'])
 assert Path(r+'.git/attempts').read_text().splitlines()==[pin+' '+land+' refs/heads/planning']*(1 if r=='A' else 2)
 files=index(r+'.git',land);receipt='.aitm/migration-receipt.json'
 print(r,land,a['tree'],len(files),'receipt',files.pop(receipt))
 assert {k:v[1] for k,v in files.items()}==x['predicted_output']['file_hashes']
 assert files['.aitm/migration/legacy-input/history.json'][1]==h(Path('history.json').read_bytes())
 archive=json.loads(git(r,'show',land+':.aitm/migration/legacy-input/index.json'))['files']
 for path,(mode,digest) in original.items():
  if path in archive:
   item=archive[path];assert item['mode']==mode and item['sha256']==digest==files[item['copy']][1],path
  else:assert files[path]==(mode,digest),path
 print('preserved',len(original),'archived',len(archive))
 assert git(r,'show',land+':.aitm/store.json')
assert ev('A.apply')['landed']==ev('B.apply')['landed']
