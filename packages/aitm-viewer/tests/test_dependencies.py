from unittest.mock import Mock, patch

from aitm_core.dependency_export import Pin, Profile, Unavailable
from aitm_viewer.dependencies import read_map


def test_private_authority():
    profile = Profile(key="private-v1", stories=())
    pin = Pin(
        repository="a" * 64,
        commit="b" * 40,
        tree="c" * 40,
        profile_digest=profile.digest(),
    )
    source = Mock(return_value=(Mock(), pin, profile, 1, False))
    with patch("aitm_viewer.dependencies.export_dependencies") as export:
        export.return_value.wire.return_value = '{"stories":[]}'
        assert read_map(source)["snapshot"] == {"stories": []}
        export.side_effect = Unavailable()
        assert read_map(source) == {"snapshot": None}
        source.return_value = (Mock(), pin, profile, 1, True)
        assert read_map(source)["pin"] == pin.model_dump()
        source.side_effect = ValueError("private")
        assert read_map(source) == {"snapshot": None}
