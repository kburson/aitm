import pytest

from aitm_core.providers.housekeeping import (
    Bindings,
    FieldBinding,
    Hold,
    Target,
    Unavailable,
)


def test_target_lookup():
    target = Target("repo", 1, "priority")
    binding = FieldBinding(target, "project", "item", "field", "single_select", True)

    class Map(Bindings):
        def lookup(self, key):
            if key != target:
                raise Unavailable("unknown target")
            return binding

    assert Map().lookup(target).field_id == "field"
    with pytest.raises(Hold):
        Map().lookup(Target("repo", 2, "priority"))
