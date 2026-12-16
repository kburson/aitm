# Dispatch and retry replay

Run from the reviewed checkout with packages/aitm-core/src and packages/aitm-core/tests/unit on PYTHONPATH. On 31da6199d, 40 previous-revision dispatches and six unrelated retries failed expectations. The corrected candidate passed all 158 cases.

~~~python
from test_metrics_strategy import base,owners,pin,strategy,event,admit
from itertools import product
future=base.model_copy(update=dict(revision='f'*64,predecessor=base.revision,effective_ms=50))
plans=strategy(pin(),pin(future,45,actor="lead",reason="reschedule"))
cases=0
errors=[]
for when,revision in product(range(10,81),(base,future)):
 result=admit(plans,event(owners[0],"assignment",when,revision),())
 expected=(when<50)==(revision==base)
 if result.admitted!=expected:errors.append((when,revision.revision[0],result.reasons))
 cases+=1
prior=owners[0]
for story,role,attempt,actor in product((2,3),('dev','review'),('one','two'),('w2','w3')):
 new=owners[1].model_copy(update=dict(story=story,role=role,attempt=attempt,actor=actor,predecessors=(prior.assignment,)))
 plan=base.model_copy(update=dict(assignments=(prior,new)))
 release=event(prior,'release',20,plan).model_copy(update=dict(operation='abandon'))
 retry=event(new,'assignment',21,plan,(release.event,)).model_copy(update=dict(attempt=attempt,operation='retry'))
 result=admit(strategy(pin(plan)),retry,(release,))
 expected=(story,role,attempt)==(2,'dev','two')
 if result.admitted!=expected:errors.append((story,role,attempt,actor,result.reasons))
 cases+=1
print(cases,'cases',len(errors),'mismatches',errors[:2],errors[-2:])
assert not errors
~~~
