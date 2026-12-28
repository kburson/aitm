from pathlib import Path
import os,sys,hashlib,shutil
d=Path.cwd();s=Path(os.environ['S']);n=int(sys.argv[1]);k=f'm{n}'
p=s/'plan/rerun'/k;p.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def copy(src,name):
 data=src.read_bytes()
 if name.endswith('-3.txt'):
  data=data.replace(str(d/src.name[:-4]).encode(),b'$X')
 assert b'\x2fUsers/' not in data and b'\x50RIVATE KEY' not in data
 (p/name).write_bytes(data)
for f in (d/'lab'/k).iterdir():copy(f,f.name)
if n==1:copy(d/'stage','stage')
for a in 'ab':
 for i in range(1,n+1):
  copy(d/f'{sys.argv[2]}-{a}-{i}.log',f'{a}-{i}.txt')
def block(f):
 return '\n### '+f.name+'\n\n```\n'+f.read_text().rstrip()+'\n```\n'
files=sorted(f for f in p.iterdir() if f.name not in ['packet.md','SHA256SUMS'])
body=(d/(k+'.md')).read_text()+'\n## File inventory · SHA256\n\n```\n'
for f in files:body+=sha(f.read_bytes())+'  '+f.name+'\n'
body+='```\n'
for i in range(1,n):
 f=p.parent/f'm{i}/packet.md'
 body+='\nUnchanged earlier driver and expectations in '+str(f.relative_to(s))+' SHA256 '+sha(f.read_bytes())+'\n'
for f in files:
 if f.name in ('qualify.py','setup.py','ignore'):continue
 if f.name in ('a-1.txt','b-1.txt') and (n>1 or f.name.startswith('b')):
  body+='\n### '+f.name+' (repeated event lines omitted here only)\n\n```\n'+'\n'.join(l for l in f.read_text().splitlines() if not l.startswith(('added ','restored ')))+'\n```\n'
 else:body+=block(f)
(p/'packet.md').write_text(body)
(p/'SHA256SUMS').write_text(''.join(sha(f.read_bytes())+'  '+f.name+'\n' for f in files+[p/'packet.md']))
print(len(body),sha(body.encode()))
