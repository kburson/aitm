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
from aitm_core.providers.projection_recovery import Binding,Grant,Acknowledgement
from aitm_github.configured_board import Board,_ADMIT
from aitm_github.configured import Route
from aitm_github.project import SET
record=json.loads(subprocess.check_output(["git","-C",here/'fixture-planning',"show",'records:.aitm/identity/'+intent.source.semantic_key+'/graduated.json']))
def filegit(args,*other,**kw):
 result=oldrun(args,*other,**kw)
 if args[:3]==['/usr/bin/git','remote','get-url']:
  assert args[-1] in ('fixture-remote','fixture-planning') and result.stdout.decode().strip()==str(here/args[-1])
  result.stdout=(local.remote_url+'\n').encode()
 return result
oldrun=subprocess.run
subprocess.run=filegit
import shlex
ex=here/'readboard'
ex.write_text('#!/bin/sh\nexec '+shlex.join([sys.executable,"-IB",str(Path(__file__).with_name("boardread.py")),str(here)])+'\n')
ex.chmod(0o700)
(here/'projection.json').write_text(json.dumps(asdict(d)))
# Fresh fixture uses Backlog from the start. Do not change configurations mid-cycle.
assert asdict(d)["repository"]==json.load(open(here/"dest.json"))["repository"] and digest(asdict(d))==digest(json.load(open(here/"dest.json")))
local=replace(local,destination=d,reader=ex,reader_hash=sha256(ex.read_bytes()).hexdigest())
op=record['intent']['operation_id']
api=Fake(d)
end=int(time.time())+1500
rev=a.repository.tip().revision
admit=dict(query=_ADMIT,variables=dict(project=d.project,content="N1"))
transition=dict(query=SET,variables=dict(project=d.project,item="I1",field="S",value=dict(singleSelectOptionId="b0")))
def request(self,actor,m,url,b=None,gate=None,**kw):
 if gate:gate()
 if b in [admit,transition]:
  what="member" if b==admit else "status"
  with (here/what).open('x') as f:
   json.dump("I1" if what=="member" else dict(field=dict(id="S"),optionId="b0",updatedAt="now"),f)
  (here/(what+'.sha')).write_text(digest([m,url,b]))
  return {}
 return api.exchange(actor,m,url,b)
Credential.request=request
if phase in ("join","transition"):
 action=dict(mode=phase,story=900001,issue="N1")
 if phase=="join":
  key=["member","N1"];body=admit;prior=["N1",None]
 else:
  action.update(item="I1",prior=None,desired="b0")
  key=["status","N1","I1",op];body=transition;prior=[None,digest(["I1","S",None])]
 effect=Effect(d,d.primary,op,Route(d,api,op,"primary").claim_key(key),digest(prior),digest(["POST","graphql",body]),phase!="join")
 permit=Permit(effect.fingerprint,end,sign("permit",digest(["permit",effect.fingerprint,end])))
 s=ac.Schedule(phase,op,end-1510,end,rev,digest(action),900001,None,((effect,permit),))
 local.active_file.write_text(s.pin(local))
 (here/'board-effect').write_text(effect.fingerprint)
 print(phase,run(local,s,sign('schedule',s.pin(local)),action),flush=True)
else:
 binding=Binding(routing=sha256(a.routing.model_dump_json().encode()).hexdigest(),repository=d.repository,namespace=d.namespace,issue=900001,source=intent.source.semantic_key,operation=op,transaction=record['operation'],publication=rev,policy=d.policy,workflow=d.workflow,state="backlog")
 grant=Grant(binding=binding,actor=d.primary.actor,repository=d.repository_id,issue_node="N1",project=d.project,item="I1",field="S",option="b0",expires=end)
 status=json.load(open(here/'status'))
 ack=Acknowledgement(grant=grant,revision=digest([rev,"I1",digest(["I1",d.binding("status").id,status])]),request_digest=digest([admit,transition]))
 (here/'ack').write_text(ack.model_dump_json())
 action={"mode":"resume","intent":intent.model_dump(mode="json"),"reservation":op,"grant":grant.model_dump(mode="json")}
 s=ac.Schedule("ack",approval,end-1510,end,rev,digest(action),900001,None)
 local.active_file.write_text(s.pin(local))
 reader=replace(local,active_file=here/"active-reader")
 rs=replace(s,operation=op,action=digest(["ack",action["grant"]]))
 reader.active_file.write_text(rs.pin(reader))
 code=run(local,s,sign('schedule',s.pin(local)),action,projection=(reader,rs,sign('schedule',rs.pin(reader))))
 print("exit",code,"unchanged",a.repository.tip().revision==rev)
