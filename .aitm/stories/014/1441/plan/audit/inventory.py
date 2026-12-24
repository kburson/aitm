"""Run from the clean recorded trunk with Python 3.13. Output goes beside this script."""
import ast, csv, hashlib, importlib.util, json, posixpath, re, subprocess
from collections import defaultdict, Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent
PIN = '6fb3d9018b1bfb27c32b715683b2fd0d11de1340'
def git(*args):
    return subprocess.check_output(['git', *args])
assert git('rev-parse','HEAD').decode().strip()==PIN and not git('status','--porcelain')
files = git('ls-files','-z').decode().rstrip('\0').split('\0')
assert sorted(files)==sorted(git('ls-tree','-r','--name-only','-z',PIN).decode().rstrip('\0').split('\0'))
paths=set(files)
assert len(paths)==len(files)
def save(name,fields,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)
def module(f):
    s=f.removesuffix('.py')
    if '/src/' in s and f.startswith('packages/'): s=s.split('/src/',1)[1]
    return s.replace('/','.').removesuffix('.__init__')
def kind(f):
    if f.endswith(('.zip','.gz','.lock','-lock.json','.generated.ts')): return 'generated-or-archive'
    if re.search(r'/(tests[^/]*|[^/]+-tests)/|/conftest.py',f): return 'verification'
    if f.endswith('.md'):return 'documentation'
    if f.startswith('.github/'):return 'workflow'
    if f.startswith('tools/'):return 'tooling'
    if '/src/' in f or '/web/' in f:return 'product'
    return 'configuration-or-asset'
def owner(f):
    return f.split('/')[1] if f.startswith('packages/') else f.split('/')[0] if '/' in f else 'workspace'
mods={module(f):f for f in files if f.endswith('.py')}
edges=set()
incoming=defaultdict(set)
outgoing=defaultdict(set)
def edge(target,sym,typ,line,condition,confidence='static'):
    if not target:return
    dest=mods.get(target,target if target in paths else '')
    if dest:
        incoming[dest].add(f)
        outgoing[f].add(dest)
    if not dest and target.startswith('tests.'):
        name=f.split('/tests/')[0]+'/'+target.replace('.','/')+'.py'
        if name in paths:
            dest=name
            incoming[dest].add(f)
            outgoing[f].add(dest)
    edges.add((f,dest or target,sym,typ,line,condition,confidence if dest else 'external-or-unresolved',PIN[:12]))
def analyze(tree):
    bindings=defaultdict(set)
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):
            for a in n.names:
                bindings[a.asname or a.name.split('.')[0]].add((a.name if a.asname else a.name.split('.')[0],''))
        elif isinstance(n,ast.ImportFrom):
            base=n.module or ''
            if n.level:
                pkg=module(f) if f.endswith('__init__.py') else module(f).rpartition('.')[0]
                try:base=importlib.util.resolve_name('.'*n.level+base,pkg)
                except (ValueError,ImportError):continue
            for a in n.names:
                full=base+'.'+a.name
                bindings[a.asname or a.name].add((full,'') if full in mods else (base,a.name))

    parents={c:n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
    for n in ast.walk(tree):
        if not isinstance(n,(ast.Import,ast.ImportFrom,ast.Call,ast.Constant)):continue
        q=n
        scope=[]
        while q in parents:
            q=parents[q]
            if isinstance(q,(ast.FunctionDef,ast.AsyncFunctionDef)):scope.append(q.name)
            if isinstance(q,ast.If):scope.append('if '+ast.unparse(q.test)[:60])
            if isinstance(q,ast.Try):scope.append('try')
        context='/'.join(reversed(scope)) or 'module'
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            base=n.module or '' if isinstance(n,ast.ImportFrom) else ''
            if isinstance(n,ast.ImportFrom) and n.level:
                pkg=module(f) if f.endswith('__init__.py') else module(f).rpartition('.')[0]
                try:base=importlib.util.resolve_name('.'*n.level+base,pkg)
                except (ValueError,ImportError):base='.'*n.level+base
            for a in n.names:
                cand=(base+'.' if base else '')+a.name
                edge(cand if cand in mods or not base else base,a.name+(' as '+a.asname if a.asname else ''),'import',n.lineno,context)
        elif isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value in mods:
            edge(n.value,'','module-string',n.lineno,context,'possible')
        elif isinstance(n,ast.Call):
            name=ast.unparse(n.func)
            if re.fullmatch(r'[a-zA-Z_]\w*(?:\.\w+)*',name):
                ident,*rest=name.split('.')
                for origin,member in bindings[ident]:
                    if origin in mods:
                        edge(origin,'.'.join(filter(None,[member,*rest])) or ident,'possible-call',n.lineno,context,'possible')
            if name.endswith(('import_module','__import__','entry_points','load_entry_point','subprocess.run','Popen','check_output','subprocess.call','check_call','execv')):
                arg=n.args[0] if n.args else None
                raw=arg.value if isinstance(arg,ast.Constant) and isinstance(arg.value,str) else '<computed>'
                edge(raw[:100],name,'dynamic-or-process',n.lineno,context,'possible')
            elif isinstance(n.func,ast.Name) and n.func.id=='run' and n.args:
                edge('<computed>','run','possible-process',n.lineno,context,'possible')
def scan(text):
    for i,line in enumerate(text.splitlines(),1):
        if len(line)>1400: continue
        if f.endswith(('.ts','.mjs','.js')):
            for ref in re.findall(r"""(?:from\s+|import\s*\(?\s*)['"]([^'"]+)['"]""",line):
                dest=posixpath.normpath(posixpath.join(posixpath.dirname(f),ref)) if ref.startswith('.') else ref
                if dest not in paths and dest.endswith('.js') and dest[:-3]+'.ts' in paths:dest=dest[:-3]+'.ts'
                edge(dest,ref,'web-import',i,'ES module')
        if f.endswith(('.md','.toml','.yml','.yaml','.json','.sh','.py','.mjs')) or f=='Makefile':
            for item in re.findall(r'\b(?:aitm_\w+|tools)(?:\.\w+)+(?:\:\w+)?',line):
                target=item.split(':')[0]
                while target not in mods and '.' in target:target=target.rpartition('.')[0]
                if target in mods:edge(target,item,'text-reference',i,kind(f),'possible')
            for item in re.findall(r'(?:packages|tools|docs|\.github)/[\w./-]+',line):
                if item in paths:edge(item,'','path-reference',i,kind(f),'possible')
            for cmd in re.findall(r'\baitm(?:-[a-z]+)? (?:--json )?[a-z][a-z-]*',line):
                edge('<cli>',cmd,'command-text',i,kind(f),'possible')
            if f.endswith(('.toml','.yml','.yaml')) and ('core.' in line or 'uses:' in line or 'run:' in line):
                for key in re.findall(r'core\.[a-zA-Z0-9_.-]+|(?:uses|run):\s*\S+',line):
                    edge('<registration>',key,'config',i,kind(f),'possible')
inventory=[]
clones=defaultdict(list)
for f in files:
    data=Path(f).read_bytes()
    k=kind(f)
    depth='metadata' if k=='generated-or-archive' else 'AST + references' if f.endswith('.py') else 'text'
    why='opaque or derived input retained intact' if depth=='metadata' else 'no executable AST' if depth=='text' else ''
    if depth!='metadata':
        text=data.decode()
        if f.endswith('.py'):
            t=ast.parse(text,filename=f)
            analyze(t)
            for n in ast.walk(t):
                if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.end_lineno-n.lineno>=4 and k=='product':
                    clones[ast.dump(n)].append((f,n.name,n.lineno,n.end_lineno))
        scan(text)
    inventory.append((f,owner(f),k,len(data),hashlib.sha256(data).hexdigest(),depth,why))
save('inventory.csv','path area purpose bytes sha256 depth restriction',inventory)
save('callers.csv','caller callee symbol edge line condition confidence revision',sorted(edges))
save('duplicates.csv','group path function start end',[(i,*r) for i,g in enumerate((x for x in clones.values() if len(x)>1),1) for r in g])
print(len(inventory),'files',len(edges),'references',Counter(kind(f) for f in files))

# Resolve computed registrations in a clean interpreter with both recorded wheels.
from aitm_core.cli.catalog import ROUTES
from aitm_core.cli.managed_catalog import MANAGED_COMMANDS
from importlib import import_module
for route, target in ROUTES.items():
    f=mods['aitm_core.cli.app']
    assert target in mods
    edge(target,'handle','registered-route',58,' '.join(route),'registry')
for route,spec in MANAGED_COMMANDS.items():
    f=mods['aitm_core.cli.managed_lifecycle']
    assert callable(getattr(import_module(spec.module),spec.handler))
    edge(spec.module,spec.handler,'registered-handler',99,' '.join(route),'registry')
f=mods['aitm_core.verification.lanes']
for platform,suffix in [('darwin','macos'),('linux','linux')]:
    edge('aitm_core.verification.containment_'+suffix,'adapter','platform-switch',108,platform,'source')
f='packages/aitm-viewer/README.md'
edge('packages/aitm-viewer/web/generate.py','generate.py','generator',24,'web types','source')
f='packages/aitm-viewer/web/build.mjs'
for asset in ('index.html','style.css'):
    edge('packages/aitm-viewer/web/'+asset,asset,'asset',10,'build','source')
for f in files:
    if f.endswith('pyproject.toml'):
        for i,line in enumerate(Path(f).read_text().splitlines(),1):
            m=re.search(r'"(aitm_[\w.]+):(\w+)"',line)
            if m:edge(m[1],m[2],'entry-point',i,'distribution','source')
f=mods['aitm_github']
for i,name in enumerate(('commands','runtime','current','current'),61):
    line=next(k for k,t in enumerate(Path(f).read_text().splitlines(),1) if t.strip().startswith(['cli_factory=', 'managed_lifecycle=', 'backlog_factory=', 'githost_factory='][i-61]))
    edge(f,name,'extension-factory',line,'extension()','source')
save('callers.csv','caller callee symbol edge line condition confidence revision',sorted(edges))
print(len(ROUTES),len(MANAGED_COMMANDS),len(edges))
