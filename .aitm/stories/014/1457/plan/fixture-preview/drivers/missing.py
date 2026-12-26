"""Read-only fault injections on signed fixture inputs immediately before signoff."""
from aitm_core.housekeeping.hosted import HostedSource
from aitm_core.housekeeping.graph import children
from aitm_core.housekeeping.routes import selected
from aitm_core.machine.profile import load_profile
from aitm_core.providers.housekeeping import Hold
from types import SimpleNamespace as NS
from dataclasses import replace

def controls(v,a,t,n,op,s,facts,native,retro):
 initial=list(a.db.iterdump())
 profile=load_profile(v.policy)
 slots=selected(profile,'review',profile.lifecycle.terminal)
 assert len(slots)==14
 req=NS(installation=v.anchor,profile=profile,life=v.at(n).domains['lifecycle'],operation=op,retro=retro,outcome=s.outcome,policy=s.policy,generation=s.generation,revision=s.revision,proof=None,slots=slots,reversal=False)
 trusted=HostedSource(native.resolve,native.read,native.authenticate)
 current=trusted.hosted_basis(req)
 assert current.scope==s and current.accepted['release-ready']
 for name in (['delivery','child-proofs'] if n==900001 else ['delivery']):
  def omit(q,k):return None if k==name else native.read(q,k)
  try:replace(trusted,read=omit).hosted_basis(req)
  except Hold as error:
   assert str(error)=='missing hosted '+name
   print('hold before signoff',str(error))
  else:raise AssertionError(name)
 if n==900001:
  proofs=facts[0]['child-proofs']
  required=facts[0]['children']
  current=facts[1]['child-housekeeping']
  children(s,required,proofs,current)
  for bad in ((),((current[0][0],'stale',*current[0][2:]),)):
   try:children(s,required,proofs,bad)
   except ValueError as e:print('child proof held before signoff',e)
   else:raise AssertionError('expected stale or missing refusal')
 assert v.remote()==t and list(a.db.iterdump())==initial
 print('no Git or provider change')
