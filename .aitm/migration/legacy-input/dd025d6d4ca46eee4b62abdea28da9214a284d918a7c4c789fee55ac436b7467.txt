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
        return json.loads(subprocess.check_output([sys.executable,"-IB",here/"parent_read.py"],cwd=folder,input=json.dumps([asdict(dest),op,r,nonce]).encode()))
    def verify(self,role,pin,sig):
        (folder/"current.sig").write_text(sig+"\n")
        return subprocess.run(["ssh-keygen","-Y","verify","-q","-n","configured-test","-f",folder/"allowed","-I",role,"-s",folder/"current.sig"],input=pin.encode()).returncode==0
    def permit(self,e):
        assert e.actor==d.bot and e.destination==d and e.operation==operation
        expiry=int(time())+300
        self.effect=e
        return Permit(e.fingerprint,expiry,sign(str(folder/"permit"),digest(["permit",e.fingerprint,expiry])))
    def exclusive(self,e):
        return e==self.effect and e.key==route.claim_key(["status",node,item,operation])
    def lookup(self,k):
        row=db.execute("select fingerprint from claims where id=?",(k,)).fetchone()
        return row[0] if row else None
    def consume(self,k,pin):
        with db:return db.execute("insert or ignore into claims values(?,?,?)",(k,pin,operation)).rowcount==1
    def exchange(self,a,m,p,b):
        assert a==d.bot
        if m=="GET":
            assert p=="repos/"+d.repository
            return dict(id=d.repository_id,full_name=d.repository,permissions=dict(push=True),archived=False)
        if p=="graphql" and b["query"].startswith("query"):
            assert b["variables"]["project"]==d.project
            return dict(data=dict(viewer=dict(databaseId=a.actor),node=dict(id=d.project,owner=dict(login=d.owner),number=24,closed=False,viewerCanUpdate=True,fields=dict(nodes=schema["fields"]["nodes"],pageInfo=dict(hasNextPage=False)))))
        e=self.effect
        assert self.lookup(e.key)==e.fingerprint and digest([m,p,b])==e.request
        assert m=="POST"
        with db:
            if p=="repos/"+d.repository+"/issues":
                assert phase=="create" and b["body"].startswith("<!-- aitm.draft/v1 ")
                db.execute("insert into issues values(?,?,NULL,'OPEN')",(number,node))
                db.execute("insert into payload values(?,?)",(number,json.dumps(b)))
                result=[number,number+100]
            else:
                assert p=="graphql"
                v=b["variables"]
                assert v["project"]==d.project
                if "content" in v:
                    assert phase=="member" and v["content"]==node
                    assert db.execute("update issues set item=? where node=? and item is NULL",(item,node)).rowcount==1
                    result=item
                else:
                    assert phase.startswith("set-") and v["item"]==item and v["field"]==d.binding("status").id and v["value"]=={"singleSelectOptionId":desired}
                    row=dict(field=dict(id=v["field"]),updatedAt=__import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),name=label,optionId=desired)
                    db.execute("insert or replace into facts values(?,?,?)",(item,v["field"],json.dumps(row)))
                    result=[item,desired]
            db.execute("insert into effects values(?,?,?,?)",(e.key,a.actor,e.request,json.dumps(result)))
        print("persisted then process death",phase,result,flush=True)
        os._exit(75)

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
from aitm_core.cli.app import main
from aitm_core.providers.projection_recovery import Binding,Grant,Acknowledgement
from aitm_github.configured_reader import Reader
import io,contextlib

from final_snapshot import snapshot
assert policy.workflow.digest==__import__('hashlib').sha256(Path('root/aitm-workflow.toml').read_bytes()).hexdigest()
tip,parent,child,count,ledger=snapshot(db)
operation="stage-"+tip
allowed_ops={operation}
route=Route(d,Operator(),operation,"bot")
assert route.read(("snapshot",tip))==[tip,parent,child,count,ledger]
def inspect(n):
 board=Board(route,n,"offline-issue-"+str(n))
 i="offline-item-"+str(n)
 return next(k for k,v in status.items() if v==board.observe(i,"status").value)
labels=[inspect(n) for n in [900001,900002]]
print(phase,tip,parent,child,count,ledger,labels,flush=True)
if phase=="baseline":
 assert tip=='f584ac7648273d4957065697fc459b70c74a8b92' and [parent,child,count]==['plan','ready-for-plan',12]
 assert labels==['Planning','Ready for Planning']
 assert subprocess.check_output(['git','-C','fixture-remote','rev-parse','trunk']).decode().strip()=='8620726aa297177c963ebdc5da6d9f9e75466b2d'
elif phase!="inspect":
 number=int(sys.argv[3])
 current=parent if number==900001 else child
 node="offline-issue-"+str(number)
 item="offline-item-"+str(number)
 label,prev={"plan":("Planning","Ready for Planning"),"dev":("Dev","Planning"),"review":("In review","Dev")}[current]
 desired=status[label]
 board=Board(route,number,node)
 assert route.read(("stage" if number==900001 else "leafstage",tip,current)) is True
 board.transition(item,status[prev],desired)
 assert inspect(number)==label
 print("confirmed",number,label,count)
