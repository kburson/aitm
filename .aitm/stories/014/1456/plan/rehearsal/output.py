from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0
from aitm_core.store.objects import Repository
import os,json,sys,collections
from pathlib import Path
g=json.load(open("links.json"));os.chdir(sys.argv[1])
repo=Repository(Path.cwd(),'refs/heads/planning');t=repo.tip()
m=map_v0(inventory_v0(os.environ['pin'],reader=repo))
folder=lambda i:f".aitm/stories/{i//100:03d}/{i}/"
origin="evidence/migration/origin.json"
blobs=repo.read_blobs(t.tree,tuple(folder(s.story)+name for s in m.stories for name in ['story.md',origin]))
ev=collections.defaultdict(list);op=collections.defaultdict(list)
for e in m.events:ev[e.story].append(e.identity)
for e in m.opaque:op[e.story].append(e.identity)
path=".aitm/migration/legacy-input/history.json"
hist={v["story"]:v for v in json.loads(repo.read_blobs(t.tree,(path,))[path])['records']}
assert set(hist)=={594,595}
for s in m.stories:
 i=s.story
 if i in hist:
  assert hist[i]['links']==g[str(i)] and s.state=='done' and len(ev[i])==3 and not op[i]
  continue
 header=json.loads(blobs[folder(i)+'story.md'].split(b'---\n',2)[1]);o=json.loads(blobs[folder(i)+origin])
 assert o['mapped_story']==s.model_dump(mode='json',exclude_none=True)
 assert ev[i]==o['legacy_occurrences'] and op[i]==o['opaque_occurrences']
 assert header['id']==i and header['state']==s.state,(i,header['state'],s.state)
 for k,v in g[str(i)].items():assert header[k.replace('_','-')]==v,(i,k,header[k.replace('_','-')],v)
print(len(g),len(m.events),len(m.opaque),len(m.dependencies),len(m.parentage),'all match',t.revision)
