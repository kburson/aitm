"""Private local PR transport. File Git only. One durable claim per ref mutation."""
import sys,subprocess,json,os,secrets,time
from pathlib import Path
from hashlib import sha256
sys.path.append(str(Path(__file__).parent))
from read import sign
from snapshot import life,tip
l=Path(sys.argv[1]).resolve()
os.chdir(l)
phase=sys.argv[2]
assert os.environ['GIT_ALLOW_PROTOCOL']=='file'
def git(where,*args):return subprocess.check_output(['git','-C',where,*args],text=True).strip()
def rev(where,ref):return git(where,'rev-parse',ref)
def write(path,value):
 with Path(path).open('x') as out:
  json.dump(value,out,sort_keys=True)
  out.flush()
  os.fsync(out.fileno())
def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
base='8620726aa297177c963ebdc5da6d9f9e75466b2d'
branch='refs/heads/fixture-900002'
target='refs/heads/trunk'
remote='fixture-remote'
assert git('root','remote','get-url',remote)==str(l/remote)
draft=json.loads(Path('fixture-draft.json').read_text())
assert draft['base']==base and draft['synthetic'] and draft['number']==910002 and draft['branch']==branch and draft['target']==target
head=rev('root',branch)
tree=rev('root',head+'^{tree}')
assert head!=base and git('root','merge-base',base,head)==base
assert git('root','status','--porcelain')==''
assert rev('root','HEAD')==head
t=tip()
child=life(t,900002)
assert child.workflow_state.state_id==('review' if phase.startswith('merge') else 'dev')
if phase=='ci':
 assert rev(remote,target)==base and rev(remote,branch)==head
 assert git(remote,'merge-tree','--write-tree',base,head)==tree
 tested=git(remote,'-c','user.name=Offline Fixture','-c','user.email=offline@example.invalid','commit-tree',tree,'-p',base,'-p',head,'-m','[#900002] Isolated merge candidate')
 assert git(remote,'show','-s','--format=%P',tested)==base+' '+head
 git(remote,'update-ref','refs/pull/910002/merge',tested,'0'*40)
 w=l/'ci-export'
 w.mkdir()
 data=subprocess.check_output(['git','-C',remote,'archive',tested])
 subprocess.run(['/usr/bin/tar','-x','-C',str(w)],input=data,check=True)
 names=git(remote,'ls-tree','-r','--name-only',tested).splitlines()
 assert set(names)=={str(p.relative_to(w)) for p in w.rglob('*') if p.is_file()}
 for name in names:
  assert (w/name).read_bytes()==subprocess.check_output(['git','-C',remote,'show',tested+':'+name])
 result=subprocess.run([sys.executable,'-B','checker.py'],cwd=w,capture_output=True)
 for k in ('stdout','stderr'):Path('ci-'+k+'.log').write_bytes(getattr(result,k))
 assert result.returncode==0 and b'19 run, 0 skipped' in result.stdout
 row=dict(simulated=True,story=900002,pr=910002,base=base,head=head,tree=tree,tested=tested,stdout=digest('ci-stdout.log'),stderr=digest('ci-stderr.log'),code=result.returncode)
 write('ci.json',row)
 print('separate fixture test',row)
 sys.exit(0)
merge=phase.startswith('merge')
prior,desired,ref=('0'*40,head,branch)
if merge:
 ci=json.loads(Path('ci.json').read_bytes())
 assert ci['head']==head and ci['tree']==tree and ci['base']==base and ci['code']==0
 assert rev(remote,branch)==head and rev(remote,'refs/pull/910002/merge')==ci['tested']
 prior,desired,ref=base,ci['tested'],target
 assert git(remote,'show','-s','--format=%P',desired)==base+' '+head
 assert rev(remote,desired+'^{tree}')==tree
 pass_record=json.loads(Path('review/record.json').read_bytes())
 assert pass_record['source']['head']==head and pass_record['verdict']=='pass'
 records=git('fixture-planning','show',t+':.aitm/stories/9000/900002/events.jsonl').splitlines()
 rows=[json.loads(v) for v in records if json.loads(v)['type'] in ('core.review.activated','core.review.invalidated')]
 assert rows[-1]['type']=='core.review.activated' and rows[-1]['data']['review_id']==pass_record['record_id']
assert phase in ('publish','publish-check','merge','merge-check')
intent=dict(actor='fixture-operator',target=remote,ref=ref,prior=prior,desired=desired,head=head,tree=tree,tip=t,story=900002,pr=910002)
key='merge' if merge else 'publish'
file=Path(key+'.claim')
now=lambda:int(time.time())
if not file.exists():
 assert phase==key
 claim=dict(intent=intent,expiry=now()+120)
 payload=json.dumps(claim,sort_keys=True)
 Path(key+'.sig').write_text(sign('permit',payload)+'\n')
 write(file,claim)
 subprocess.run(['ssh-keygen','-Y','verify','-q','-n','configured-test','-f','allowed','-I','permit','-s',key+'.sig'],input=payload.encode(),check=True)
 assert tip()==t and now()<claim['expiry'] and json.loads(file.read_bytes())==claim
 if merge:
  git(remote,'update-ref',ref,desired,prior)
 else:
  git('root','push','--force-with-lease='+ref+':',remote,head+':'+ref)
 print('file Git committed then death',intent,flush=True)
 os._exit(75)
assert json.loads(file.read_bytes())['intent']==intent
nonce=secrets.token_hex(12)
proof,sig=json.loads(subprocess.check_output([sys.executable,'-IB',Path(__file__).with_name('ref-read.py'),key,nonce]))
Path('git-read.sig').write_text(sig+'\n')
subprocess.run(['ssh-keygen','-Y','verify','-n','configured-test','-f','allowed','-q','-I','read','-s','git-read.sig'],input=proof.encode(),check=True)
assert json.loads(proof)==[intent,desired,nonce]
print('independent signed observer, no resend',ref,desired,digest(file))
