from pathlib import Path
import hashlib,subprocess,os,json,tomllib,sysconfig
def h(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git','-C',os.environ['P'],*args])
def read(rev,f):return git('show',rev+':'+f)
old='fd23641b40399bbb715bbb82615925277e1f030b'
p='9ce59b491d0bb63a7edfa005019c8639353874ec'
c='85d27e75b21e2d9699ecb0638f89b1a813a40bdc'
assert git('rev-parse',old).decode().strip()==old
a='.aitm/stories/014/1455/plan/'
s='.aitm/stories/014/1458/'
for rev in (old,p):
 row="| 30 | #1458 Activate the installation | 2–3 | #1456, #1457 |".encode()
 rows=[v for v in read(rev,a+'index.md').splitlines() if v.startswith(b'| 30 |') or b'| #1458 Activate' in v]
 assert rows==[row]
 body=read(rev,a+'delivery.md')
 assert h(body)=='2d138fc543ba60aa7f4f1e8d89b82dbdcf6a66c6d816f4374bb5d7d9551f370d'
 print(rev,h(body),row.decode())
frag=body.split(b'## 30 ')[1].split(b'\n',1)[1].split(b'## 40 ')[0].strip()
assert h(frag)=='e3efb665116be2f3fd019dbc8782c53bb1da76a8e1aa26bb56d00b9b3580eba0' and frag in read(old,s+'story.md')
assert h(read(p,s+'story.md'))=='e561ecccb64dd85c192a80af240aef570ba55f9b3e04c4bfd3d0ccd4a1a65db9'
doc=Path('docs/association.md').read_bytes()
assert h(doc)=='3cac75d6e2f9af84d918e65ea4442461faa8fd21d2d9f229c19dc4a66142af39' and doc.endswith(body)
for role in ('design','plan'):assert h(read(p,s+role+'/migration-only.md')).encode() in doc
assert b'protected trunk' in read(p,s+'plan/migration-only.md')
cfg=tomllib.loads(read(c,'aitm.user.toml').decode())['store']
assert (cfg['code_repository'],cfg['trunk'],cfg['branch'])==('kburson/aitm','trunk','planning')
pr=json.load(open(Path(os.environ['Q'])/'audit-1455-1459/pr-results.json'))['data']['repository']
for i in (1464,1466,1467):
 x=pr['p'+str(i)];oid=x['mergeCommit']['oid']
 assert x['number']==i and x['mergedAt'] and x['baseRefName']==cfg['trunk'] and '#1458' in x['title']
 git('merge-base','--is-ancestor',oid,c)
 print(i,x['baseRefName'],oid)
for role in ('aitm_core','aitm_github'):
 root=Path(sysconfig.get_path('purelib'))/role
 files=list(root.rglob('*.py'));assert files
 for path in files:assert path.read_bytes()==read(c,'packages/'+role.replace('_','-')+'/src/'+role+'/'+str(path.relative_to(root)))
 print('verified',role,len(files))
