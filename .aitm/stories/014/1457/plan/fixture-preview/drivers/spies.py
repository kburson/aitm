"""Additional black-box transcript of the already committed test calls."""
import sys,os,subprocess,json,unittest
from pathlib import Path
os.chdir(Path(sys.argv[1])/'ci-export')
ci=json.loads(Path('../ci.json').read_bytes())
for path in Path('.').rglob('*.py'):
 assert path.read_bytes()==subprocess.check_output(['git','-C','../fixture-remote','show',ci['tested']+':'+str(path)])
sys.path.insert(0,os.getcwd())
from tools.board_sync.tests.test_details import Preview
invoke=Preview.invoke
def measured(self,args,*rest,**kw):
 out,err,spy=invoke(self,args,*rest,**kw)
 counts={k:getattr(spy,k).call_count for k in ['change_relationship','commit_files','write_blockers']}
 print(json.dumps(dict(command=args,stdout=out,stderr=err if not kw.get('invalid') else err.splitlines()[-1],writes=counts)))
 return out,err,spy
Preview.invoke=measured
assert unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Preview)).wasSuccessful()
