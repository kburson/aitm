from pathlib import Path
import json,sys
from aitm_github.source import digest
from aitm_github.connection_trust import sign_read
from aitm_github.configured_board import _ITEM
root=Path(sys.argv[1])
t,op,r,nonce=json.load(sys.stdin)
d=json.load(open(root/'projection.json'))
assert t==digest(d)
if r[0]=='prior':
 import subprocess
 def readref(repo,ref):return subprocess.check_output(['git','-C',root/repo,'rev-parse',ref],text=True).strip()
 assert r[1]==(root/'active').read_text()
 assert r[2:]==[readref('fixture-remote','trunk'),readref('fixture-planning','records')]
 value=True
elif r[0]=='exclusive':value=(root/'active').read_text()==r[1] and (root/'board-effect').read_text()==r[2]
elif r[0]=='graphql':
 assert r[1]['query']==_ITEM and r[1]['variables']['number']==900001
 def page(rows):return dict(pageInfo=dict(hasNextPage=False),totalCount=len(rows),nodes=rows)
 rows=[] if not (root/'status').exists() else [json.load(open(root/'status'))]
 items=[] if not (root/'member').exists() else [dict(id="I1",isArchived=False,project=dict(id=d['project']),fieldValues=page(rows))]
 value=dict(data=dict(viewer=dict(databaseId=d["reader"]),repository=dict(databaseId=d["repository_id"],nameWithOwner=d["repository"],issue=dict(number=900001,id="N1",state="OPEN",projectItems=page(items)))))
elif r[0]=='receipt':
 name='member' if r[5]=='I1' else 'status'
 assert (root/name).exists() and (root/(name+'.sha')).read_text()==r[4] and r[3]==d['primary']['actor']
 value=True
elif r[0] in ('publication','issuer','acknowledgement'):
 ack=json.load(open(root/'ack'))
 if r[0]=='publication':value=r[1]==ack['grant']['binding']
 elif r[0]=='issuer':value=r[1]==ack
 else:
  assert r[1]==ack['grant']
  value=ack
else:raise AssertionError
print(json.dumps([value,sign_read(root/'reader',digest(['read',digest([d,op,d['reader'],r,nonce]),value]))]))
