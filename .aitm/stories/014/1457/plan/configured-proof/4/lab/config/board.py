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
if phase=="start":
    db.executescript("""
    create table claims(id primary key,fingerprint,operation);
    create table effects(id primary key,actor,request,observed);
    create table issues(number primary key,node,item,state);
    create table facts(item,field,data,primary key(item,field));
    insert into issues values(999999,'synthetic',NULL,'OPEN');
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
        return dest==d and op=="admission" and a==d.bot and all(subprocess.check_output(["git","-C","root","remote","get-url",r],text=True).strip()==str(Path.cwd()/r) for r in ("fixture-planning","fixture-remote"))
    def observe(self,dest,op,r,nonce):
        return json.loads(subprocess.check_output([sys.executable,"-IB",here/"read.py"],input=json.dumps([asdict(dest),op,r,nonce]).encode()))
    def verify(self,role,pin,sig):
        Path("current.sig").write_text(sig+"\n")
        return subprocess.run(["ssh-keygen","-Y","verify","-q","-n","configured-test","-f","allowed","-I",role,"-s","current.sig"],input=pin.encode()).returncode==0
    def permit(self,e):
        assert e.actor==d.bot and e.destination==d and e.operation=="admission"
        expiry=int(time())+300
        self.effect=e
        return Permit(e.fingerprint,expiry,sign("permit",digest(["permit",e.fingerprint,expiry])))
    def exclusive(self,e):
        return e==self.effect and e.key==route.claim_key(["status","synthetic","item","admission"])
    def lookup(self,k):
        row=db.execute("select fingerprint from claims where id=?",(k,)).fetchone()
        return row[0] if row else None
    def consume(self,k,pin):
        with db:return db.execute("insert or ignore into claims values(?,?,?)",(k,pin,"admission")).rowcount==1
    def exchange(self,a,m,p,b):
        assert a==d.bot
        if m=="GET":
            assert p=="repos/"+d.repository
            return dict(id=d.repository_id,full_name=d.repository,permissions=dict(push=True),archived=False)
        assert p=="graphql" and m=="POST"
        v=b["variables"]
        assert v["project"]==d.project
        if b["query"].startswith("query"):
            return dict(data=dict(viewer=dict(databaseId=a.actor),node=dict(id=d.project,owner=dict(login=d.owner),number=24,closed=False,viewerCanUpdate=True,fields=dict(nodes=schema["fields"]["nodes"],pageInfo=dict(hasNextPage=False)))))
        e=self.effect
        assert self.lookup(e.key)==e.fingerprint and digest([m,p,b])==e.request
        with db:
            if "content" in v:
                assert v["content"]=="synthetic" and phase=="start"
                db.execute("update issues set item='item' where node='synthetic'")
                result="item"
            else:
                assert phase=="resume" and v["item"]=="item" and v["field"]==d.binding("status").id and v["value"]=={"singleSelectOptionId":status["Backlog"]}
                row=dict(field=dict(id=v["field"]),updatedAt="2026-12-25T00:00:00Z",name="Backlog",optionId=status["Backlog"])
                db.execute("insert into facts values(?,?,?)",("item",v["field"],json.dumps(row)))
                result=["item",status["Backlog"]]
            db.execute("insert into effects values(?,?,?,?)",(e.key,a.actor,e.request,json.dumps(result)))
        print("persisted",phase,result,flush=True)
        os._exit(75)

route=Route(d,Operator(),"admission","bot")
board=Board(route,999999,"synthetic")
assert board.join()=="item"
board.transition("item",None,status["Backlog"])
assert phase in ("verify","repeat")
assert not any(k in sys.modules for k in ("aitm_github.project24","aitm_github.local_inputs"))
print(phase,db.execute("select count(*) from claims join effects using(id)").fetchone()[0],"confirmed",board.observe("item","status").value)
