import sys,json,hashlib,sysconfig,zipfile
from pathlib import Path
from types import SimpleNamespace
from aitm_github.host import Scope,FIELDS
from aitm_github.adoption import Terminal,Hold
from aitm_github.project24 import PROJECT
from aitm_github.issuance import DraftIssuer,PlanEntryIssuer
from aitm_github import pilot_draft
def sha(b):return hashlib.sha256(b).hexdigest()
o=Path(sys.argv[1])
print(sys.version,sha((o/'install/bin/aitm').read_bytes()))
for w in sorted((o/'wheels').glob('*.whl')):
 p=w.name.split('-')[0]
 with zipfile.ZipFile(w) as z:
  names=[n for n in z.namelist() if n.startswith(p+'/') and not n.endswith('/')]
  assert all(Path('packages',p.replace('_','-'),'src',n).read_bytes()==z.read(n)==(Path(sysconfig.get_path('purelib'))/n).read_bytes() for n in names)
  print(p,len(names),sha(w.read_bytes()))
def scope(repo,project,n):return Scope(repo,1450406435,project,n,17,tuple((k,'test-field-'+str(i)) for i,k in enumerate(sorted(FIELDS))))
test='kburson/aitm-m2-524-check'
assert scope(test,'sandbox',25)
for cls in (Scope,pilot_draft.Scope):
 assert cls is Scope
 try:scope('kburson/aitm',PROJECT,24)
 except ValueError as e:print('scope rejected:',e)
 else:raise AssertionError
calls=[]
class Host:
 def authorized(self,*args):return True
 def isolated_pilot(self,s):return True
 def prepare_send(self,*args):calls.append('prepared');return lambda key:calls.append(key)
for r,p in [('kburson/aitm',PROJECT),('kburson/aitm','sandbox'),(test,PROJECT),(test,'sandbox')]:
 s=SimpleNamespace(repo=r,project=p)
 t=Terminal(s,'signoff',Host(),lambda:True)
 try:t.prepare_send(s,object())
 except Hold as e: assert str(e)=='live cutover disabled';print(r,'real project' if p==PROJECT else 'other project',e)
 else:assert r==test and p=='sandbox'
assert calls==['prepared'];print('mock disposable preparation only, no sends')
