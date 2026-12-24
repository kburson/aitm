"""Run with isolated installed Core and GitHub. Output contains no local paths."""
import importlib.metadata as md
import subprocess, sys
from aitm_core.machine.slots import WORKFLOW_BUILTINS as direct
from aitm_core.managed.integration_resource import WORKFLOW_BUILTINS as forwarded
assert direct is forwarded
print("Workflow builtins object identity confirmed")
for name in ('machine.slots','cli.lifecycle','cli.explanation','reviews.activation','recovery','managed.integration_resource'):
    script=f'import aitm_core.{name},sys;print(sorted(n.split(".")[-1] for n in sys.modules if n.startswith("aitm_core.managed.")))'
    print(name,subprocess.check_output([sys.executable,'-IB','-c',script],text=True).strip())
for pkg in ('aitm-core','aitm-github'):
    for e in md.distribution(pkg).entry_points:
        assert callable(e.load())
        print(pkg,e.group,e.name,e.value)
