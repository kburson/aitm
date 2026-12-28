"""Test reader. Verify file Git claims and synthetic effects before signing."""
from pathlib import Path
import json,sys,subprocess
from aitm_github.connection_trust import sign_read
from aitm_github.source import digest
here=Path(sys.argv[1])
target,op,r,nonce=json.load(sys.stdin)
d=json.loads((here/'dest.json').read_bytes())
assert digest(d)==target
def git(*a):return subprocess.check_output(['git','-C',here/'fixture-planning',*a])
def blob(path):return json.loads(git('show','records:'+path))
if r[0]=='prior':
 import subprocess
 def readref(repo,ref):return subprocess.check_output(['git','-C',here/repo,'rev-parse',ref],text=True).strip()
 assert r[1]==(here/'active').read_text()
 assert r[2:]==[readref('fixture-remote','trunk'),readref('fixture-planning','records')]
 v=True
elif r[0]=='issuance':
 _,ns,marker,res,claim=r
 key=res['key']
 assert blob('.aitm/identity/'+key+'/reservation.json')['reservation']==res
 assert blob('.aitm/identity/'+key+'/claim-1.json')==claim and claim['generation']==1
 assert marker==json.load(open(here/'marker'))
 v=True
elif r[0]=='GET':
 items=[json.load(open(here/'posted'))] if (here/'posted').exists() else []
 v=items if '?' in r[1] else items[0]
elif r[0]=='receipt':
 row=json.load(open(here/'posted'))
 assert r[3]==row['user']['id']==d['primary']['actor'] and r[5]==[row['number'],row['id']]
 assert r[4]==json.load(open(here/'request'))
 v=True
elif r[0]=='exclusive':
 v=(r[1]==(here/'active').read_text() and r[2]==(here/'effect').read_text())
else: raise ValueError(r[0])
print(json.dumps([v,sign_read(here/'reader',digest(['read',digest([d,op,d['reader'],r,nonce]),v]))]))
