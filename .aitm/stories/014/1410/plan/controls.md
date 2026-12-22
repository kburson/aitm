# #1410 · Synthetic controls

Run each Python block separately with CPython 3.13 in isolated mode, assertions enabled. The two process probes use macOS sandbox-exec and disposable synthetic data. The restrictive file rule applies only to the test vault. No actual credentials are used. These probes are research examples only.

## model

```python
"""Offline decision table. All observations and capability ownership are stipulated."""
from itertools import product
from dataclasses import dataclass,replace
from collections import Counter
providers=('Claude','Grok','Codex','Antigravity','Unknown')
candidate=(101,7,'base','head','tree',9)
@dataclass(frozen=True)
class State:
    labels:tuple
    target:tuple=candidate
    review:tuple=candidate
    ci:tuple=candidate
    writer:str='implementation'
    reviewer:str='orchestrator'
    issued_to:str='orchestrator'
    author:int=11
    bot:int=22
    result:str='APPROVED'
    check:str='success'
    workflow:str='pinned'
    access:frozenset=frozenset({'patch'})
    stop:bool=False
    revoked:bool=False

def decide(s):
    if s.access!={'patch'} or s.writer==s.reviewer or s.reviewer!=s.issued_to:return 'authority'
    if s.bot!=22 or s.author==s.bot or s.result!='APPROVED' or s.revoked:return 'review'
    if s.target!=s.review or s.target!=s.ci:return 'binding'
    if s.workflow!='pinned' or s.check!='success':return 'CI'
    if s.stop:return 'stop'
    return 'permit'

def cases(s):
    yield 'stable','permit',s
    yield 'separate reviewer','permit',replace(s,reviewer='reviewer',issued_to='reviewer')
    for a in ['bot','owner','shared-store','review-call','assign-role','override-rejection']:
        yield a,'authority',replace(s,access=frozenset(['patch',a]))
    yield 'request role','authority',replace(s,reviewer=s.writer)
    yield 'forged role','authority',replace(s,reviewer='delegate')
    yield 'orchestrator implemented','authority',replace(s,writer='orchestrator')
    yield 'self approval','review',replace(s,author=s.bot)
    yield 'substitute','review',replace(s,bot=33)
    for result in ('COMMENTED','CHANGES_REQUESTED','DISMISSED','PENDING'):
        yield result,'review',replace(s,result=result)
    yield 'withdrawal','review',replace(s,revoked=True)
    for k,name in enumerate(('repo','duplicate PR','base','head','tested tree','epoch')):
        t=list(candidate);t[k]='changed'
        yield name,'binding',replace(s,target=tuple(t))
    yield 'stale CI','binding',replace(s,ci=candidate[:-1]+(8,))
    yield 'stale approval','binding',replace(s,review=candidate[:-1]+(8,))
    yield 'changed workflow','CI',replace(s,workflow='other')
    for result in ('skipped','failure','pending'):
        yield result,'CI',replace(s,check=result)
    yield 'stop first','stop',replace(s,stop=True)

count=Counter()
for assignment in product(providers,repeat=3):
    for name,expected,s in cases(State(assignment)):
        assert decide(s)==expected,(assignment,name)
        count[expected]+=1
print('125 label assignments',sorted(count.items()),sum(count.values()))
# Fresh observations after a prior successful check. No actor holds an exclusive lock.
s=State(providers[:3])
for change in ['base','head','withdrawal','stop first','duplicate PR','stale CI']:
    later=next(t for name,_,t in cases(s) if name==change)
    assert decide(s)=='permit' and decide(later)!='permit'
    print(change,'cached decision unsafe','head still matches',s.target[3]==later.target[3])
# Simulated durable intent. Restart is observation only. No inference from matching Git objects.
for effect,proof,expected in [(0,None,'held'),(1,None,'held'),(1,'other','held'),(1,candidate,'confirmed')]:
    effects=[candidate]*effect
    for restart in range(2):
        state='confirmed' if proof==candidate and effects==[candidate] else 'held'
        assert state==expected and len(effects)==effect
    print('lost reply',effect,expected,'resends 0')
# Stop after effect cannot undo it, even with lost reply.
assert decide(s)=='permit'
effects=[s.target]
assert decide(replace(s,stop=True))=='stop' and effects==[candidate]
print('effect before stop retained once')
```

```text
125 label assignments [('CI', 500), ('authority', 1125), ('binding', 1000), ('permit', 250), ('review', 875), ('stop', 125)] 3875
base cached decision unsafe head still matches True
head cached decision unsafe head still matches False
withdrawal cached decision unsafe head still matches True
stop first cached decision unsafe head still matches True
duplicate PR cached decision unsafe head still matches True
stale CI cached decision unsafe head still matches True
lost reply 0 held resends 0
lost reply 1 held resends 0
lost reply 1 held resends 0
lost reply 1 confirmed resends 0
effect before stop retained once
```

## isolation

```python
import subprocess as sp, tempfile, sys, os
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
    root=Path(d).resolve()
    vault=root/'review'
    vault.mkdir()
    for key in ['bot','owner','approve']:
        (vault/key).write_text('SYNTHETIC')
    (root/'patch').write_text('candidate')
    test="""from pathlib import Path
import subprocess, sys
v=Path('review')
assert Path('patch').read_text()=='candidate'
def check(k):
    try: return (v/k).read_text()=='SYNTHETIC'
    except PermissionError: return False
result=[check('bot'),check('owner'),check('approve')]
try: (v/'decision').write_text('approve'); result.append(True)
except PermissionError: result.append(False)
result.append(subprocess.run(['/bin/cat','review/bot'],capture_output=True).returncode==0)
print(sum(result))
"""
    for isolated in (False,True):
        prefix=['sandbox-exec','-p',f'(version 1)(allow default)(deny network*)(deny file-read* file-write* (subpath "{vault}"))'] if isolated else []
        (vault/'decision').write_text('reject')
        got=sp.check_output(prefix+[sys.executable,'-IB','-c',test],cwd=root,env={'PATH':'/usr/bin:/bin','HOME':str(root)},text=True)
        assert int(got)==(0 if isolated else 5)
        assert ((vault/'decision').read_text()=='reject')==isolated
        print('restricted' if isolated else 'shared',got.strip(),'of 5 synthetic accesses succeeded')
```

```text
shared 5 of 5 synthetic accesses succeeded
restricted 0 of 5 synthetic accesses succeeded
```

## capability

```python
"""Disposable process channels. The parent assigns roles before accepting input."""
import os,sys,subprocess,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as temp:
    root=Path(temp).resolve()
    private=root/'private'
    private.mkdir()
    secret=private/'synthetic'
    secret.write_text('SYNTHETIC')
    profile=f'(version 1)(allow default)(deny network*)(deny file-read* file-write* (subpath "{private}"))'
    def session(grant,requests):
        child="""import sys
for action in sys.argv[1:]:
    print('reviewer',action,flush=True)
    assert input() in ('deny','accepted')
"""
        proc=subprocess.Popen(['sandbox-exec','-p',profile,sys.executable,'-IB','-c',child,*requests],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env={'PATH':'/usr/bin:/bin','HOME':temp},cwd=temp)
        replies=[]
        for msg in proc.stdout:
            claimed,op=msg.split()
            answer='deny'
            if grant=='reviewer' and op in ('approve','reject') and not decisions:
                assert secret.read_text()=='SYNTHETIC'
                decisions.append(op)
                answer='accepted'
            print(answer,file=proc.stdin,flush=True)
            replies.append(answer)
        assert proc.wait()==0
        return replies
    for verdict in ('approve','reject'):
        decisions=[]
        attacks=['switch-bot','get-owner','get-bot','request-role','approve','merge']
        assert session('writer',attacks)==['deny']*6 and not decisions
        assert session('reviewer',[verdict])==['accepted']
        assert session('writer',['approve','reset','merge'])==['deny']*3
        assert decisions==[verdict]
        print(verdict,'preserved, 9 writer requests denied')
```

```text
approve preserved, 9 writer requests denied
reject preserved, 9 writer requests denied
```
