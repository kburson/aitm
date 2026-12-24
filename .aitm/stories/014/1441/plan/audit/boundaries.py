"""Offline assertion harness. Execute with an isolated Python and the two installed wheels."""
from types import SimpleNamespace as NS
from aitm_core.providers.housekeeping import Hold
from aitm_github import extension
from aitm_github.adoption import Terminal, authorized_session, runtime
from aitm_github.project24 import PROJECT
from aitm_github import ordered, pickup

def refused(op):
    try:
        op()
    except Hold:
        return
    raise AssertionError('expected Hold')
class Session:
    live=True
    def authenticated(self):return self.live
    def matches(self,a,b):return a is installation and b is policy
installation,policy=object(),object()
a,b=Session(),Session()
select=extension().managed_lifecycle.factory
assert select(installation,policy) is None
with authorized_session(a):
    r=select(installation,policy)
    assert r.session is a and ordered.active(r) and pickup._active(r)
    assert runtime(object(),policy) is None and runtime(installation,object()) is None
    try:
        with authorized_session(b):
            assert not ordered.active(r) and not pickup._active(r)
            assert select(installation,policy).session is b
            raise ValueError('nested exit')
    except ValueError:
        pass
    assert select(installation,policy).session is a
    a.live=False
    assert not ordered.active(r) and not pickup._active(r)
    assert select(installation,policy) is None
assert select(installation,policy) is None
refused(lambda: authorized_session(a).__enter__())
print('nested exception reset, missing context, stale, foreign installation and policy passed')
class Fake:
    ok=True
    isolated=True
    live=True
    def __init__(self):self.calls=[];self.effects=set()
    def authorized(self,s,o):return self.ok
    def isolated_pilot(self,s):return self.isolated
    def prepare_send(self,s,d):
        def send(key):
            self.calls.append(key)
            self.effects.add(key)
        return send
host=Fake()
for repo,project,isolated in [('kburson/aitm','other',True),('test/local',PROJECT,True),('test/local','other',False)]:
    host.isolated=isolated
    scope=NS(repo=repo,project=project)
    t=Terminal(scope,'op',host,lambda:host.live)
    refused(lambda:t.apply(scope,None,'key'))
host.isolated=True
refused(lambda:t.require(scope,'wrong'))
refused(lambda:t.require(None,'op'))
for field in ('ok','isolated','live'):
    guarded=t.prepare_send(scope,None)
    setattr(host,field,False)
    refused(lambda:guarded('key'))
    setattr(host,field,True)
assert not host.calls
print('protected repository, board, non-isolated, wrong operation or scope, three pre-send drifts: 0 sends')
t.apply(scope,None,'key')
assert len(host.calls)==len(host.effects)==1
t.apply(scope,None,'key')
assert len(host.calls)==2 and len(host.effects)==1
print('authorized fake retry: 2 calls, 1 effect via fake idempotency only')
