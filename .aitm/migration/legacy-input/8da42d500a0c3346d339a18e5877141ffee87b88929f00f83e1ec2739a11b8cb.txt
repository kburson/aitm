from aitm_core.providers.projection_recovery import Binding,Grant,Acknowledgement,Observation,verified
from pathlib import Path
import sys
assert Path(sys.modules[verified.__module__].__file__).is_relative_to(sys.prefix)
class Reader:
 def resolve(self,b):return Grant(binding=b,actor=9,repository=42,issue_node="I",project="P",item="T",field="F",option="O",expires=4000000000)
 def active(self,g):return True
 def receipt(self,g):return Acknowledgement(grant=g,revision="a",request_digest="b"*64)
 def authenticate(self,a):return True
 def observe(self,g):return Observation(grant=g,revision="a",complete=True)
 def attest_namespace(self,g):return True
for ns in ("42","github:kburson/aitm"):
 b=Binding(routing="a"*64,repository="kburson/aitm",namespace=ns,issue=1,source="b"*64,operation="op",transaction="tx",publication="c"*40,policy="d"*64,workflow="e"*64,state="backlog")
 result=verified(Reader(),b,lambda:True)
 print(ns,result)
 assert result==(ns=="42")
