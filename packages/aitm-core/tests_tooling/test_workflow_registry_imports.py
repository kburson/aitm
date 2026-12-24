"""Cold import checks against the installed wheel, outside pytest's module cache."""

import subprocess
import sys
from textwrap import dedent

import pytest


def _isolated(script, *args):
    result = subprocess.run(
        [sys.executable, "-IB", "-c", dedent(script), *args],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_cold_lifecycle():
    _isolated(
        """
        import sys
        from aitm_core.cli import lifecycle

        managed = {name.removeprefix("aitm_core.managed.") for name in sys.modules
                   if name.startswith("aitm_core.managed.")}
        assert {"claims", "lifecycle_runtime"} <= managed, managed
        extra = managed & {"governed_state", "incarnations", "integration_resource",
                           "provision", "retirement_fence", "targets"}
        assert not extra, sorted(extra)

        import ast
        import inspect
        from aitm_core.machine import slots
        tree = ast.parse(inspect.getsource(lifecycle))
        sources = [stmt.module for stmt in tree.body if isinstance(stmt, ast.ImportFrom)
                   for name in stmt.names if name.name == "WORKFLOW_BUILTINS"]
        assert sources == ["aitm_core.machine.slots"], sources
        assert lifecycle.WORKFLOW_BUILTINS is slots.WORKFLOW_BUILTINS
        """
    )


@pytest.mark.parametrize(
    "module, function",
    [("recovery", "_reopen_operation"), ("reviews.activation", "_local_basis")],
    ids=["recovery", "activation"],
)
def test_deferred_registry_source(module, function):
    _isolated(
        """
        import ast
        import inspect
        import sys
        from importlib import import_module

        consumer = import_module("aitm_core." + sys.argv[1])
        assert "aitm_core.managed.integration_resource" not in sys.modules
        assert "WORKFLOW_BUILTINS" not in vars(consumer)
        tree = ast.parse(inspect.getsource(getattr(consumer, sys.argv[2])))
        fn = tree.body[0]
        first = fn.body[int(ast.get_docstring(fn) is not None)]
        assert isinstance(first, ast.ImportFrom), ast.dump(first)
        assert first.module == "aitm_core.machine.slots", first.module
        assert [name.name for name in first.names] == ["WORKFLOW_BUILTINS"]
        """,
        module,
        function,
    )


def test_registry_identity():
    _isolated(
        """
        import hashlib
        import sys
        from types import SimpleNamespace
        from aitm_core.machine import slots
        from aitm_core.ext.registry import RegistryStatus, load_extensions

        builtins = slots.WORKFLOW_BUILTINS
        ids = [slot.id for slot in builtins]
        assert len(ids) == len(set(ids)) == 32
        digest = hashlib.sha256(chr(10).join(ids).encode()).hexdigest()
        assert digest == "720ec0f66df37e921906f35a1281ad6967c3182391a04ee58b750fb02573afa3"
        policy = SimpleNamespace(
            config=SimpleNamespace(extensions=SimpleNamespace(enabled=()))
        )
        registry = load_extensions(policy, builtins=builtins)
        for slot in builtins:
            decision = registry.resolve(slot.id)
            assert decision.status == RegistryStatus.ENABLED, slot.id
            assert decision.registration is slot, slot.id
        assert "aitm_core.managed.integration_resource" not in sys.modules

        from aitm_core.managed import integration_resource
        assert integration_resource.WORKFLOW_BUILTINS is builtins
        assert integration_resource.INTEGRATION_RESOURCE is slots.INTEGRATION_RESOURCE
        """
    )
