"""Prepare real locked dependencies offline with installed Core cache primitives."""
from pathlib import Path
import sys,json,tomllib
sys.path.append(str(Path(__file__).parent))
import verify as v
from aitm_core.verification.capture import capture_inputs,_discard
from aitm_core.verification.provision import _identify,_cache,_receipt_path,_receipt_bytes,EnvironmentReceipt,provision,validate_environment,UV_INSTALLER,CACHE_FILESYSTEM as fs
assert v.policy.config.test.prepare_network=='deny'
w=v.Workspace(v.anchor)
with w.lock():
 lease=w.require(v.StoryRef(story=v.n),v.lease.identity,v.lease.generation,v.lease.session)
assert lease==v.lease and v.state()=='dev'
capture=capture_inputs(v.anchor,lease,v.policy)
try:
 def current():return _identify(v.anchor,lease,v.policy,capture)
 i=current()
 assert i.source==v.head
 src=capture.source_directory
 project=tomllib.loads((src/'pyproject.toml').read_text())['project']
 assert project['dependencies']==[]
 assert tomllib.loads((src/'uv.lock').read_text())['package']==[dict(name=project['name'],version=project['version'],source={'virtual':'.'})]
 cache=_cache(v.anchor)
 assert cache.resolve().is_relative_to(v.l.resolve())
 marker=_receipt_path(cache,i)
 with fs.lock(marker):
  assert not marker.exists() and not marker.is_symlink() and i==current()
  staged=fs.stage_runtime(cache/'runtime')
  environment=staged/'environment'
  assert not environment.exists()
  with fs.scratch(staged) as scratch:
   UV_INSTALLER.prepare_locked(Path(i.tools.installer),Path(i.tools.python),src,environment,scratch,offline=True)
  fs.seal(environment)
  inventory=fs.inventory(environment,i.tools.python)
  assert i==current() and not marker.exists() and not marker.is_symlink()
  receipt=EnvironmentReceipt(identity=i,runtime=staged.name,inventory_digest=inventory)
  raw=_receipt_bytes(receipt.model_dump(mode='json',by_alias=True))
  fs.publish_receipt(marker,raw)
 result=provision(v.anchor,lease,v.policy,capture,offline=True)
 assert result.status=='ready' and result.prepared.directory==environment and result.prepared.receipt==receipt
 assert validate_environment(v.anchor,lease,v.policy,capture,result.prepared).status=='ready'
 pins=dict(identity=i.digest,inventory=inventory,runtime=staged.name,receipt=v.sha(raw),capture=i.capture,source=i.source.commit,tree=i.source.tree,installer=i.tools.installer_digest,python=i.tools.python_digest,project=i.project_digest,lock=i.lock_digest,policy=i.policy_digest,provision=result.status)
 print(json.dumps(pins,sort_keys=True))
finally:
 _discard(capture.directory)
