import subprocess,os,pytest
from pathlib import Path
original=subprocess.Popen
class Probe(original):
 def __init__(self,args,*a,**kw):
    if isinstance(args,(tuple,list)) and Path(args[0]).name=='aitm':
        with open(Path(__file__).parent/'attempts','a') as out:print('cli',file=out)
        kw['env']=dict(kw.get('env') or os.environ,PYTHONPATH=str(Path(__file__).parent/'probe'))
    super().__init__(args,*a,**kw)
subprocess.Popen=Probe
raise SystemExit(pytest.main(['-q','-p','no:cacheprovider','packages/aitm-core/tests/integration/test_core_walk.py::test_complete_cli_walk[packaged]']))
