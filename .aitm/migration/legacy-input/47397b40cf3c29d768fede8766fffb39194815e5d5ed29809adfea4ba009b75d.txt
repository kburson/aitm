import sys,sqlite3,json,subprocess,time
from pathlib import Path
from hashlib import sha256
sys.path.append(str(Path(__file__).parent))
from read import sign,records
from snapshot import snapshot,git,life,blob
from aitm_github.pickup import Grant
req=json.load(sys.stdin)
db=records()
t,p,c,n,h=snapshot(db)
assert (p,c,n)==('dev','plan',14)
assert [json.loads(v)['name'] for v, in db.execute("select data from facts order by item")]==['Dev','Planning']
l=life(t,900002)
assert l.jit and l.jit.outcome=='accepted'
draft=json.loads(Path('fixture-draft.json').read_text())
g=Grant.model_validate_json(blob(t,'.aitm/stories/9000/900002/attachments/pickup.json'))
assert draft['synthetic'] and draft['status']=='draft' and draft['story']==900002 and draft['number']==g.number
assert draft['source']==g.source.commit and draft['base']==g.base and draft['branch']==g.branch and draft['target']==g.target.ref and draft['store']==g.installation
assert g.proof_refs==('fixture-draft:'+sha256(Path('fixture-draft.json').read_bytes()).hexdigest(),)
assert g.source.commit==subprocess.check_output(['git','-C','root','rev-parse',g.branch],text=True).strip()
assert g.base==subprocess.check_output(['git','-C','fixture-remote','rev-parse',g.target.ref],text=True).strip()
assert t==git('rev-parse','records').decode().strip()
proof=json.dumps([req,g.model_dump(mode='json'),t,h,int(time.time())],sort_keys=True)
print(json.dumps([proof,sign('read',proof)]))
