"""Admission only. Existing synthetic issue, no real or proposed work selected."""
import json,os,sys,sqlite3,subprocess,importlib
from pathlib import Path
from dataclasses import asdict
from time import time
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import Repository
from aitm_core.services import preflight_policy
from aitm_github.configured import Account,Destination,Field,Route,Permit
from aitm_github.configured_board import Board
from aitm_github.source import digest
from aitm_core.providers.housekeeping import Hold
for name in ("aitm_core","aitm_github.configured_board","aitm_github.configured"):
    assert Path(importlib.import_module(name).__file__).resolve().is_relative_to(Path(sys.prefix))
here=Path(__file__).resolve().parent
sys.path.append(str(here))
from read import sign
os.chdir(sys.argv[1])
phase=sys.argv[2]
db=sqlite3.connect("provider.db")
if phase=="create":
    db.executescript("""
    create table claims(id primary key,fingerprint,operation);
    create table effects(id primary key,actor,request,observed);
    create table issues(number primary key,node,item,state);
    create table facts(item,field,data,primary key(item,field));
    create table payload(number primary key,body);
    """)
def installation():
    return _active_installation(Repository(Path.cwd()/"root","refs/heads/records"))[0]
anchor=installation()
policy=preflight_policy(anchor).policy
assert policy
schema=json.loads((here/"fields.json").read_text())
status={}
fields=[]
for f in schema["fields"]["nodes"]:
    name=f["name"]
    key={"Blocked-By":"blocked","Linked pull requests":"linked-pr"}.get(name,name.lower().replace(" ","-"))
    extra={}
    choices=f.get("options",[])
    if key=="disposition":
        underlying=json.loads((here/"witness.json").read_text())["issueFieldValue"]["field"]
        extra=dict(issue_field=underlying["id"],witness=1449)
        choices=underlying["options"]
    f=Field(key,f["id"],f["dataType"],tuple((x["name"],x["id"]) for x in choices),**extra)
    if key=="status":status=dict(f.options)
    fields.append(f)
d=Destination(anchor.code_repository,1450406435,anchor.issuer.numbering_namespace,anchor.store.store_uuid,anchor.store.planning_remote,anchor.store.code_default_ref,anchor.store.planning_ref,policy.source.digest,policy.workflow.digest,schema["id"],"kburson",24,tuple(fields),Account("primary",801),Account("bot",802),801)
assert d.repository=="kburson/aitm" and d.namespace=="github:"+d.repository
class Operator:
    def current(self):return d
    def installation(self):return anchor
    def active(self,dest,op,a):
        return dest==d and op in allowed_ops and a==d.bot and all(subprocess.check_output(["git","-C",folder/"root","remote","get-url",r],text=True).strip()==str(folder/r) for r in ("fixture-planning","fixture-remote"))
    def observe(self,dest,op,r,nonce):
        return json.loads(subprocess.check_output([sys.executable,"-IB",here/"read.py"],cwd=folder,input=json.dumps([asdict(dest),op,r,nonce]).encode()))
    def verify(self,role,pin,sig):
        (folder/"current.sig").write_text(sig+"\n")
        return subprocess.run(["ssh-keygen","-Y","verify","-q","-n","configured-test","-f",folder/"allowed","-I",role,"-s",folder/"current.sig"],input=pin.encode()).returncode==0
folder=Path.cwd()
number=900001
node="offline-issue-"+str(number)
item="offline-item-"+str(number)
def git(*args):
    return subprocess.check_output(["git","-C",folder/"fixture-planning",*args],text=True).strip()
def one(suffix):
    path,=[p for p in git("ls-tree","-r","--name-only","records").splitlines() if p.endswith(suffix)]
    return json.loads(git("show","records:"+path))
from aitm_core.providers.backlog import GraduationIntent
from aitm_github.configured_issues import IssueHost
from aitm_core.cli import decompose as dc
from aitm_core.events import fold,core_reducers
from aitm_core.models.operations import story_event_path
from aitm_core.machine.kinds import evaluate_kind_guard
from types import SimpleNamespace
def snapshot():
 return [git('rev-parse','records'),*[db.execute('select count(*) from '+table).fetchone()[0] for table in ['claims','effects','issues']],db.execute('select data from facts where field=?',(next(f.id for f in fields if f.key=='status'),)).fetchall()]
prior=snapshot()
def blob(p):return subprocess.check_output(["git","-C",folder/"fixture-planning","show",prior[0]+":"+p])
life=fold(blob(story_event_path(number)).splitlines(keepends=True),core_reducers()).domains['lifecycle']
assert life.workflow_state.state_id=='plan' and not life.relationships.children
plan=life.accepted_documents['plan']
blobs={e.path:blob(e.path) for e in life.accepted_documents.values()}
call=SimpleNamespace(identifier="core.plan.pickup-basis-current",story=life,policy_digest=policy.source.digest,blobs=blobs)
out=evaluate_kind_guard(call,source=None,aggregate=None)
print('before',prior,'plan',plan.canonical_digest,'guard',out,flush=True)
assert 'accepted-child-scope-empty' in str(out)
service=dc.install_entry_finalizer(dc.GraduationService(anchor,dc.OperationOwner(actor=dc.EventActor(kind="tool",harness="aitm-cli"))))
target=dc.DeliveryTarget(repository=anchor.code_repository,ref=anchor.code_remote_ref or anchor.store.code_default_ref)
source,intent,finalization,existing=dc.prepare_entry(service,number,"first",plan.canonical_digest,"preapproved",target)
assert not existing
operation=intent.operation_id
allowed_ops={operation}
route=Route(d,Operator(),operation,"bot")
issuer=IssueHost(route).issuer(intent)
route.active()
assert route.read(("dev-parent",number,intent.source_digest)) is False
print('active route, signed dev-parent false')
try: print(issuer.allows(intent))
except Hold: print("plan entry issuance admission held")
else:raise AssertionError
print("after",snapshot())
assert snapshot()==prior
