"""Installed CLI with file Git remotes, test account and real signatures."""
import os,sys,json,subprocess,time
from pathlib import Path
from dataclasses import asdict,replace
from hashlib import sha256
import aitm_github.connection as ac
from aitm_github.connection_entry import run
from aitm_github.connection_issuer import approved_request
from aitm_core.providers.backlog import GraduationIntent
from aitm_github.source import digest
from aitm_github.configured import Effect,Permit
from aitm_github.connection_trust import Credential,Journal,Keys
from aitm_core.store.objects import Repository
from aitm_core.setup.init import _active_installation
from aitm_core.services import preflight_policy
assert Path(ac.__file__).is_relative_to(sys.prefix) and os.environ['GIT_ALLOW_PROTOCOL']=='file'
sys.path.append(sys.argv[1])
from test_configured import destination,Fake
here=Path(sys.argv[2])
phase=sys.argv[3]
os.chdir(here/'root')
a,_=_active_installation(Repository(Path.cwd(),'refs/heads/records'))
p=preflight_policy(a,cached=True).policy
d=replace(destination(a.code_repository),reader=12,installation=a.store.store_uuid,remote=a.store.planning_remote,planning_ref=a.store.planning_ref,code_ref=a.store.code_default_ref,policy=p.source.digest,workflow=p.workflow.digest)
d=replace(d,fields=(replace(d.fields[0],options=(("Backlog","b0"),)+d.fields[0].options),)+d.fields[1:])
intent=GraduationIntent.model_validate_json((here/'approved.json').read_bytes())
approval=intent.operation_id
marker,body=approved_request(d,intent)
exe=here/'observe'
if phase=='issue':
 for role in ('owner','verifier','reader'):
  subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-f',here/role],check=True)
 journal=Journal.create(here/'journal')
 (here/'identity').write_text(journal.identity)
 import shlex
 exe.write_text('#!/bin/sh\nexec '+shlex.join([sys.executable,'-IB',str(Path(__file__).with_name('watch.py')),str(here)])+'\n')
 exe.chmod(0o700)
 (here/'dest.json').write_text(json.dumps(asdict(d)))
 (here/'marker').write_text(json.dumps(marker))
else:
 journal=Journal(here/'journal',(here/'identity').read_text())
keys=Keys(*((here/(r+'.pub')).read_text().split()[1] for r in ('owner','reader','verifier')))
checksum=sha256(exe.read_bytes()).hexdigest()
local=ac.Local(d,keys,Credential(exe,checksum,here),exe,checksum,journal,here/'active','git@github.com:'+d.repository+'.git',p.revision)
def sign(role,pin):
 return subprocess.check_output(['ssh-keygen','-Y','sign','-q','-n','aitm-'+role,'-f',here/'owner','-'],input=pin.encode()).decode().strip()
action={'mode':phase,'intent':intent.model_dump(mode='json')}
path='repos/'+d.repository+'/issues'
end=int(time.time())+600
effects=()
if phase=='issue':
 key=digest(['configured/v1',d.repository_id,d.project,'draft:'+intent.source.semantic_key])
 effect=Effect(d,d.primary,approval,key,digest(['absent',body['body']]),digest(['POST',path,body]),False)
 effects=((effect,Permit(effect.fingerprint,end,sign('permit',digest(['permit',effect.fingerprint,end])))),)
 (here/'effect').write_text(effect.fingerprint)
else:action['reservation']=intent.source.semantic_key
s=ac.Schedule(phase,approval,end-610,end,a.repository.tip().revision,digest(action),None,None,effects)
sig=sign('schedule',s.pin(local))
local.active_file.write_text(s.pin(local))
oldrun=subprocess.run
def remote(args,*other,**kw):
 result=oldrun(args,*other,**kw)
 if args[:3]==['/usr/bin/git','remote','get-url']:
  assert args[-1] in ('fixture-remote','fixture-planning') and result.stdout.decode().strip()==str(here/args[-1])
  result.stdout=(local.remote_url+'\n').encode()
 return result
subprocess.run=remote
api=Fake(d)
def request(self,actor,m,url,b=None,gate=None,**kw):
 if gate:gate()
 if url==path:
  assert phase=='issue' and b==body and m=='POST'
  with (here/'posted').open('x') as f:json.dump(dict(number=900001,id=10001,user=dict(id=actor.actor),repository_url='https://api.github.com/repos/'+d.repository,**b),f)
  (here/'request').write_text(json.dumps(digest([m,url,b])))
  raise TimeoutError
 return api.exchange(actor,m,url,b)
Credential.request=request
print('Core operation',phase,flush=True)
code=run(local,s,sig,action)
print('code',code,'sends',int((here/'posted').exists()),'tip',a.repository.tip().revision)
