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
folder=Path(sys.argv[1]).resolve()
phase="terminal"
db=sqlite3.connect(folder/"provider.db")
def installation():
    return _active_installation(Repository(folder/"root","refs/heads/records"))[0]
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
        return json.loads(subprocess.check_output([sys.executable,"-IB",here/"terminal_read.py"],cwd=folder,input=json.dumps([asdict(dest),op,r,nonce]).encode()))
    def verify(self,role,pin,sig):
        (folder/"current.sig").write_text(sig+"\n")
        return subprocess.run(["ssh-keygen","-Y","verify","-q","-n","configured-test","-f",folder/"allowed","-I",role,"-s",folder/"current.sig"],input=pin.encode()).returncode==0
    def permit(self,e):
        assert e.actor==d.bot and e.destination==d and e.operation==operation
        expiry=int(time())+300
        assert e.key in allowed_keys and e.exclusive
        self.effect=e
        self.expiry=expiry
        return Permit(e.fingerprint,expiry,sign(str(folder/"permit"),digest(["permit",e.fingerprint,expiry])))
    def exclusive(self,e):
        return e==self.effect and e.key in allowed_keys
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
        key=allowed_keys[e.key]
        assert key in ('size','estimate','actual','actual-coverage','cost','disposition','issue','status')
        assert time()<self.expiry
        with db:
            db.execute("begin immediate")
            prior,=db.execute("select state from issues where number=? and item=? and node=?",(number,item,node)).fetchone()
            assert prior==("CLOSED" if key=="status" else "OPEN")
            if key=='issue':
                assert m=="PATCH" and p=="repos/"+d.repository+"/issues/"+str(number) and b==dict(state="closed",state_reason="completed")
                assert db.execute("update issues set state='CLOSED' where number=? and state='OPEN'",(number,)).rowcount==1
                result=[node,"COMPLETED"]
            else:
                assert m=="POST" and p=="graphql"
                v=b["variables"]; f=d.binding(key)
                row=dict(field=dict(id=f.id),updatedAt=__import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat())
                if key=="disposition":
                    desired=dict(f.options)['Delivered']
                    assert v==dict(field=f.issue_field,issue=node,option=desired)
                    row["issueFieldValue"]=dict(field=dict(id=f.issue_field,options=[dict(name=n,id=i) for n,i in f.options]),optionId=desired)
                else:
                    from aitm_github.project import SET
                    assert b['query']==SET and v['project']==d.project and v['item']==item and v['field']==f.id
                    (tag,desired),=v['value'].items()
                    if key in ('status','size'):
                        assert tag=='singleSelectOptionId'
                        label,=[n for n,i in f.options if i==desired]
                        row.update(name=label,optionId=desired)
                        if key=='size':desired=label
                        else:assert label=='Done'
                    else:
                        assert tag==('text' if key=='actual-coverage' else 'number')
                        row[tag]=desired
                if key=='status':
                    assert db.execute("update facts set data=? where item=? and field=?",(json.dumps(row),item,f.id)).rowcount==1
                    result=[item,desired]
                else:
                    db.execute("insert into facts values(?,?,?)",(item,f.id,json.dumps(row)))
                    result=[item,key,desired]
            with (folder/"dispatch.jsonl").open("a") as log:
                rowlog=dict(key=e.key,fingerprint=e.fingerprint,method=m,operation=operation,story=number,item=item,issue=node,project=d.project,policy=d.policy,workflow=d.workflow,actor=a.actor,field=key,request=e.request,prior=e.prior,result=result,at=int(time()),expiry=self.expiry)
                assert rowlog["at"]<self.expiry
                log.write(json.dumps(rowlog,sort_keys=True)+"\n")
                log.flush();os.fsync(log.fileno())
            db.execute("insert into effects values(?,?,?,?)",(e.key,a.actor,e.request,json.dumps(result)))
        print('persisted then process death',operation,key,result,e.key,file=sys.__stdout__,flush=True)
        os._exit(75)

def initialize(n,op):
    global number,item,node,operation,allowed_ops,allowed_keys,route,board
    assert n in (900001,900002)
    number=n
    item='offline-item-'+str(n)
    node='offline-issue-'+str(n)
    operation=op
    allowed_ops={op}
    allowed_keys={}
    route=Route(d,Operator(),op,'bot')
    board=Board(route,n,node)
    return route,board
