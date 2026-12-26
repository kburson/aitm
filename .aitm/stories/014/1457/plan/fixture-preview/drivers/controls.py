"""Negative transport controls against the installed Route with claim and send traps."""
import sys,os,time,json
from dataclasses import replace
from pathlib import Path
sys.path.append(str(Path(__file__).parent))
import project_operator as a
from snapshot import tip
from read import sign,digest,records
from aitm_core.providers.housekeeping import Hold
from aitm_github.configured import Route,Permit
os.chdir(a.folder)
db=records()
def snapshot():return [tip(),list(db.iterdump())]
initial=snapshot()
sub=900002
original,board=a.initialize(sub,'read-only-negative-controls')
key=['fixture-negative',sub]
body=board.mutation(a.item,'status',a.status['Done'])
a.allowed_keys[original.claim_key(key)]='status'
class Test(a.Operator):
 def current(self):
  if fault=='unconfigured':return None
  if fault=='foreign-project':return replace(a.d,number=25)
  if fault=='wrong-remote':return replace(a.d,remote='wrong-file-remote')
  return super().current()
 def exchange(self,account,m,p,b):
  assert m=='GET' or b['query'].startswith('query'), 'unexpected dispatch'
  result=super().exchange(account,m,p,b)
  if m=='GET':
   if fault=='permission':result['permissions']['push']=False
  else:
   if fault=='field':result['data']['node']['fields']['nodes']=[]
   if fault=='actor':result['data']['viewer']['databaseId']=a.d.primary.actor
  return result
 def permit(self,e):
  if fault=='no-grant':return None
  if fault=='expired':
   self.effect=e
   expiry=int(time.time())-5
   return Permit(e.fingerprint,expiry,sign('permit',digest(['permit',e.fingerprint,expiry])))
  p=super().permit(e)
  if fault=='wrong-intent':return replace(p,fingerprint='0'*64)
  return p
 def consume(self,*args):raise AssertionError('unexpected claim')
 def lookup(self,k):
  if fault=='uncertain':return 'unresolved'
  return super().lookup(k)
 def observe(self,*args):
  value,sig=super().observe(*args)
  return ([],sig) if fault=='stale-read' else (value,sig)
fault='clean'
r=Route(a.d,Test(),a.operation,'bot')
r.check()
for fault in ('unconfigured','foreign-project','wrong-remote','permission','field','actor','no-grant','expired','wrong-intent','prior','uncertain','stale-read','missing-receipt'):
 try:
  if fault=='missing-receipt':r.receipt(key,'POST','graphql',body,[a.item,a.status['Done']])
  else:r._send(key,'previous','POST','graphql',body,lambda:'drift' if fault=='prior' else 'previous',exclusive=True)
 except Hold:
  assert snapshot()==initial
  print('hold, no claims or effects',fault)
 else:raise AssertionError(fault)
