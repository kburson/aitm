import sys,atexit,os
if os.path.basename(sys.argv[0])=='aitm':
    hits=set()
    def record(f,e,a):
        if e=='call' and f.f_globals.get('__name__','').startswith(('aitm_core.','aitm_github.')):
            hits.add(f.f_globals['__name__']+' '+f.f_code.co_name)
    @atexit.register
    def report():
        sys.setprofile(None)
        with open(os.path.dirname(__file__)+'/../processes/'+str(os.getpid()),'w') as out:
            print('\n'.join(sorted(hits)),file=out)
    sys.setprofile(record)
