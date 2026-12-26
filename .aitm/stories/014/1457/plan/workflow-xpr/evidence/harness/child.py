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
                assert phase=="issue" and b["body"].startswith("<!-- aitm.plan-entry/v1 ")
                db.execute("insert into issues values(?,?,NULL,'OPEN')",(number,node))
                db.execute("insert into payload values(?,?)",(number,json.dumps(b)))
                result=[number,number+100]
            elif p=="repos/"+d.repository+"/issues/900001/sub_issues":
                assert phase=="link" and b=={"sub_issue_id":900102}
                db.execute("insert into links values(900001,900002)")
                result=[900002,900001]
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
number=900002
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
from authority import life,tip,assess
from aitm_core.cli import decompose as dc
from aitm_core.providers.backlog import IssueRef
from aitm_core.providers.backlog import ActionKey
from hashlib import sha256
if phase=="prepare":
    assert assess(d).status=="blocked"
    p=life(tip(),900001)
    assert not p.relationships.children and p.workflow_state.state_id=="plan"
    plan=p.accepted_documents["plan"]
    service=dc.install_entry_finalizer(dc.GraduationService(anchor,dc.OperationOwner(actor=dc.EventActor(kind="tool",harness="aitm-cli"))))
    target=dc.DeliveryTarget(repository=anchor.code_repository,ref=anchor.code_remote_ref or anchor.store.code_default_ref)
    source,intent,finalization,existing=dc.prepare_entry(service,900001,"first",plan.canonical_digest,"entry-approval",target)
    assert not existing and source.plan_digest==plan.canonical_digest
    config=dict(source="plan",status=status["Planning"],permissions={"issue-plan-entry":"entry-approval","link-plan-entry":"link-approval"})
    for role in ("design","plan"):
        config[role]=sha256((folder.parent/"docs"/(role+".md")).read_bytes()).hexdigest()
        assert config[role]==p.accepted_documents[role].raw_digest
    Path("actions.json").write_text(json.dumps(config))
    Path("entry.json").write_text(intent.model_dump_json())
    db.execute("create table if not exists links(parent,child primary key)")
    print("entry source",source.identity,source.plan_digest,source.entry_digest)
    sys.exit()
approved=GraduationIntent.model_validate_json(Path("entry.json").read_bytes())
operation="link-approval" if phase in ("link","linked") else approved.operation_id
allowed_ops={operation}
def mounted(op):
    global operation
    operation=op
    allowed_ops.add(op)
    return Route(d,Operator(),operation,"bot")
route=mounted(operation)
host=IssueHost(route)
if phase in ("issue","recover","capture","ack","repeat","stale"):
    issuer=host.issuer(approved)
    os.chdir(folder/"root")
    before=git("rev-parse","records")
    if phase=="issue":
        args=["decompose","900001","--entry","first","--expected-plan",approved.source.plan_digest]
    else:
        args=["graduate","resume",one("/"+approved.source.semantic_key+"/reservation.json")["reservation"]["intent"]["operation_id"]]
    class Capture:
        def resolve(self,b):
            assert b.issue==number and b.publication==before and b.operation==args[-1]
            (folder/"leaf-binding").write_text(b.model_dump_json())
            return None
    reader=None if phase=="issue" else Capture()
    if phase in ("ack","repeat","stale"):
        g=Grant.model_validate_json((folder/"leaf-grant").read_bytes())
        if phase=="stale":g=g.model_copy(update={"expires":1})
        # Recreate issuer and reader on the same invocation. Route operations differ.
        reader=Reader(mounted(g.binding.operation),g)
        operation=approved.operation_id
    sys.argv=["aitm","--json",*args]
    out=io.StringIO()
    with contextlib.redirect_stdout(out):code=main(plan_entry_issuer=issuer,projection_reader=reader)
    print(out.getvalue()[:1300],flush=True)
    r=json.loads(out.getvalue());r=r.get("result",r)
    assert code==0 and r["issue"]==number and r["publication"]=="verified",r
    if phase in ("ack","repeat","stale"):
        assert before==git("rev-parse","records")
        assert bool(r["pending"])==(phase=="stale"),r
elif phase in ("link","linked"):
    action=ActionKey(operation_id=operation,action_id="link")
    result=host.link(action,IssueRef(issuer=anchor.issuer,number=number),IssueRef(issuer=anchor.issuer,number=900001))
    print(result,flush=True)
    assert result.status=="completed"
elif phase=="initial":
    assert assess(d).code=="child-not-ready"
elif phase=="ready":
    assert assess(d).status=="pass"
else:
    b=Binding.model_validate_json(Path("leaf-binding").read_bytes())
    operation=b.operation
    route=mounted(operation)
    board=Board(route,number,node)
    if phase in ("member","member-again"):assert board.join()==item
    if phase.startswith("set-") or phase.startswith("verify-"):
        label=phase.split("-",1)[1]
        desired=status[label]
        board.transition(item,None,desired)
    if phase=="seal":
        g=Grant(binding=b,actor=802,repository=d.repository_id,issue_node=node,project=d.project,item=item,field=d.binding("status").id,option=status["Backlog"],expires=int(time())+20000)
        Path("leaf-grant").write_text(g.model_dump_json())
        from aitm_github.project import SET
        from aitm_github.projection_reader import _ADMIT
        requests=[dict(query=_ADMIT,variables=dict(project=d.project,content=node)),dict(query=SET,variables=dict(project=d.project,item=item,field=g.field,value=dict(singleSelectOptionId=g.option)))]
        ack=Acknowledgement(grant=g,revision=digest([b.publication,item,board.observe(item,"status").version]),request_digest=digest(requests))
        Path("leaf-ack").write_text(ack.model_dump_json())
        Path("leaf-ack.sig").write_text(sign("permit",digest(ack.model_dump()))+"\n")

print(phase,"confirmed",git("rev-parse","records"),db.execute("select count(*) from effects").fetchone()[0])
