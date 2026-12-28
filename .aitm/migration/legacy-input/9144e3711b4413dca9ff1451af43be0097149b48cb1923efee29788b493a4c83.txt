import os,sys,json,secrets,subprocess
from pathlib import Path
from aitm_github.source import digest
os.chdir(sys.argv[1]); nonce=secrets.token_hex(32)
doc,sig=json.loads(subprocess.check_output([sys.executable,'-IB',Path(__file__).with_name('post.py'),nonce]))
Path('post.sig').write_text(sig+'\n')
subprocess.run(['ssh-keygen','-Y','verify','-q','-n','configured-test','-f','allowed','-I','read','-s','post.sig'],input=digest([doc,nonce]).encode(),check=True)
print(json.dumps(doc,indent=2,sort_keys=True))
