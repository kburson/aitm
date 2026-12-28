import hashlib, json,subprocess,os,sys
from pathlib import Path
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
for ref,rev in [('planning',pin),('trunk',os.environ['code'])]:
 files=index('restore.git',ref)
 assert files==index('A',rev)==index('B',rev)
 print(ref,rev,len(files),h(json.dumps(files,sort_keys=True).encode()))
