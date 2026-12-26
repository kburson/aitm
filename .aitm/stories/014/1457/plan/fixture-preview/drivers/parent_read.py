"""Independent process reading the durable simulated service and Git refs."""
import json,sys,sqlite3,subprocess
from aitm_github.source import digest
from pathlib import Path
from hashlib import sha256
from dataclasses import asdict

def sign(role,pin):
    return subprocess.check_output(["ssh-keygen","-Y","sign","-q","-n","configured-test","-f",role],input=pin.encode()).decode().strip()

def records():
    return sqlite3.connect("file:provider.db?mode=ro",uri=True)

def page(rows):
    return dict(nodes=rows,totalCount=len(rows),pageInfo=dict(hasNextPage=False))

def answer(d,op,r):
    db=records()
    if r[0]=="snapshot":
        sys.path.append(str(Path(__file__).parent))
        from final_snapshot import snapshot
        return snapshot(db)
    if r[0] in ("issue-plan-entry","link-plan-entry"):
        sys.path.append(str(Path(__file__).parent))
        from authority import authorize
        return authorize(d,op,r,db)
    if r[0]=="leafstage":
        sys.path.append(str(Path(__file__).parent))
        from leafstate import state
        return state(".")== (r[1],r[2],[]) and op=="stage-"+r[1]
    if r[0]=="stage":
        sys.path.append(str(Path(__file__).parent))
        from state import state
        return state(".")== (r[1],r[2],[900002]) and op=="stage-"+r[1]
    if r[0]=="GET":
        path=r[1]; root="repos/"+d["repository"]+"/issues"
        assert path.startswith(root)
        rows=[dict(number=n,id=n+100,user=dict(id=802),repository_url="https://api.github.com/repos/"+d["repository"],state="open",**json.loads(b)) for n,b in db.execute("select number,body from payload order by number")]
        if path.startswith(root+"?"):return rows
        if path==root+"/900002/parent":
            return rows[0] if db.execute("select count(*) from links").fetchone()[0] else None
        if path.startswith(root+"/900001/sub_issues?"):
            return rows[1:] if db.execute("select count(*) from links").fetchone()[0] else []
        row,=[v for v in rows if path==root+"/"+str(v["number"])]
        return row
    leaf=Path("leaf-binding").exists() and json.loads(Path("leaf-binding").read_text())["operation"]==op
    prefix="leaf-" if leaf else ""
    if r[0]=="publication":
        b=r[1]
        git=lambda *a:subprocess.check_output(["git","-C","fixture-planning",*a],text=True).strip()
        assert b==json.loads(Path(prefix+"binding").read_text()) and b["operation"]==op
        stream=f".aitm/stories/9000/{b['issue']}/events.jsonl"
        first=json.loads(git("show",b["publication"]+":"+stream).splitlines()[0])
        return git("rev-parse","records")==b["publication"] and first["type"]=="core.story.graduated" and first["operation_id"]==b["transaction"]
    if r[0] in ("issuer","acknowledgement"):
        ack=json.loads(Path(prefix+"ack").read_text())
        assert subprocess.run(["ssh-keygen","-Y","verify","-q","-n","configured-test","-f","allowed","-I","permit","-s",prefix+"ack.sig"],input=digest(ack).encode()).returncode==0
        return ack if r[0]=="acknowledgement" and r[1]==ack["grant"] else r[1]==ack
    if r[0]=="receipt":
        _,key,pin,actor,request,result=r
        row=db.execute("select fingerprint,actor,request,observed,operation from claims join effects using(id) where id=?",(key,)).fetchone()
        return row is not None and row==(pin,actor,request,json.dumps(result),op)
    if r[0]=="graphql":
        assert r[1]["query"].startswith("query ConfiguredIssue")
        args=r[1]["variables"]
        assert args["owner"]+"/"+args["repo"]==d["repository"]
        n=args["number"]
        if n==1449:
            issue="witness"
            item="fixture"
            values=[json.loads(Path(__file__).with_name("witness.json").read_text())]
            state="CLOSED"
        else:
            issue,item,state=db.execute("select node,item,state from issues where number=?",(n,)).fetchone()
            values=[json.loads(v) for v, in db.execute("select data from facts where item=?",(item,))]
        items=[] if item is None else [dict(id=item,isArchived=False,project=dict(id=d["project"]),fieldValues=page(values))]
        return dict(data=dict(viewer=dict(databaseId=d["reader"]),repository=dict(databaseId=d["repository_id"],nameWithOwner=d["repository"],issue=dict(id=issue,number=n,state=state,stateReason="COMPLETED" if state=="CLOSED" else None,projectItems=page(items)))))
    raise ValueError(r[0])

if __name__=="__main__":
    d,op,r,nonce=json.load(sys.stdin)
    v=answer(d,op,r)
    pin=digest(["read",digest([d,op,d["reader"],r,nonce]),v])
    print(json.dumps([v,sign("read",pin)]))
