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
