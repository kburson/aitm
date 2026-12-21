from unittest.mock import Mock, patch

import pytest
from aitm_core.dependency_export import Pin, Profile, Unavailable, repository_digest
from aitm_viewer.dependencies import read_map


def test_private_authority():
    profile = Profile(key="private-v1", stories=())
    pin = Pin(
        repository=repository_digest("local"),
        commit="b" * 40,
        tree="c" * 40,
        profile_digest=profile.digest(),
    )
    source = Mock(return_value=(Mock(identity="local"), pin, profile, 1, False))
    with patch("aitm_viewer.dependencies.export_dependencies") as export:
        export.return_value.wire.return_value = '{"stories":[]}'
        assert read_map(source)["snapshot"] == {"stories": []}
        export.side_effect = Unavailable()
        assert read_map(source) == {"snapshot": None}
        source.return_value = (Mock(identity="local"), pin, profile, 1, True)
        assert read_map(source)["pin"] == pin.model_dump()
        source.side_effect = ValueError("private")
        assert read_map(source) == {"snapshot": None}


@pytest.mark.parametrize("failed", [False, True])
@pytest.mark.parametrize(
    "change", ["deny", "repository", "pin", "profile", "epic", "retain"]
)
def test_changed_authority_returns_no_metadata(change, failed):
    repo = Mock(identity="local")
    profile = Profile(key="private-v1", stories=())
    pin = Pin(
        repository=repository_digest(repo.identity),
        commit="b" * 40,
        tree="c" * 40,
        profile_digest=profile.digest(),
    )
    grant = (repo, pin, profile, 1, True)
    other = Profile(key="limited-v1", stories=())
    after = {
        "deny": ValueError("private"),
        "repository": (Mock(identity="other"), pin, profile, 1, True),
        "pin": (repo, pin.model_copy(update={"tree": "d" * 40}), profile, 1, True),
        "profile": (
            repo,
            pin.model_copy(update={"profile_digest": other.digest()}),
            other,
            1,
            True,
        ),
        "epic": (repo, pin, profile, 2, True),
        "retain": (repo, pin, profile, 1, False),
    }[change]
    source = Mock(side_effect=[grant, after])
    with patch("aitm_viewer.dependencies.export_dependencies") as export:
        export.return_value.wire.return_value = '{"stories":["private"]}'
        if failed:
            export.side_effect = Unavailable()
        assert read_map(source) == {"snapshot": None}
        export.assert_called_once_with(repo, pin, profile)
        assert source.call_count == 2
