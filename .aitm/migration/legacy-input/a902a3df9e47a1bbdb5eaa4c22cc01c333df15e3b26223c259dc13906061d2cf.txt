import json,sys,subprocess
from pathlib import Path
sys.path.append(str(Path(__file__).parent))
from read import sign
key,nonce=sys.argv[1:]
claim=json.loads(Path(key+'.claim').read_bytes())
intent=claim['intent']
assert intent['target']=='fixture-remote'
observed=subprocess.check_output(['git','-C','fixture-remote','rev-parse',intent['ref']],text=True).strip()
proof=json.dumps([intent,observed,nonce])
print(json.dumps([proof,sign('read',proof)]))
