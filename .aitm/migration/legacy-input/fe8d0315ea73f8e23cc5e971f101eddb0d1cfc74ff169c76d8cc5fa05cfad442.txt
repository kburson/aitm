import sys,subprocess,shutil,os
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
dst.mkdir()
for name in ['fixture-planning','fixture-remote','root']:
 shutil.copytree(src/name,dst/name,ignore=shutil.ignore_patterns("bindings",".state") if name=="root" else None,symlinks=True)
for name in ['provider.db','anchor']:shutil.copyfile(src/name,dst/name)
os.chdir(dst/'root')
for r in ['fixture-planning','fixture-remote']:
 subprocess.run(['git','remote','set-url',r,str(dst/r)],check=True)
for name in ['pre-commit','pre-push','pre-merge-commit']:
 f=Path('.git/hooks')/name
 s=f.read_text()
 assert ' -m aitm_core.setup.hooks ' in s
 f.write_text(s.split('exec ')[0]+'exec '+sys.executable+' -m '+s.split(' -m ')[1])
os.chdir(dst)
for role in ['permit','read']:
 subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-f',role],check=True)
 with open('allowed','a') as f:f.write(role+' '+Path(role+'.pub').read_text())
