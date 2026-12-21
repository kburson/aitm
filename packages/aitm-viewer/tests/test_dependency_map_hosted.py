"""D8 synthetic release boundaries. No credentials, checkout or external I/O."""

import base64
import hashlib
import json
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from tools.story_dashboard import hosted_map as maps


def digest(data):
    return hashlib.sha256(data).hexdigest()


def envelope(raw=b"pagegraph"):
    return "a" * 32 + "." + base64.b64encode(raw).decode()


@pytest.fixture
def approved(monkeypatch):
    files = {"index.html": b"page", "map.json": b"graph"}
    monkeypatch.setattr(maps, "LENGTHS", {k: len(v) for k, v in files.items()})
    inventory = {k: digest(v) for k, v in files.items()}
    monkeypatch.setattr(
        maps, "PIN", digest(json.dumps(inventory, sort_keys=True).encode())
    )
    return files


def test_exact_map_only_with_current_grant(approved):
    value = envelope()
    assert maps.validate(value, digest(value.encode())) == approved
    for denied in ("", value.replace("a", "b", 1)):
        with pytest.raises(ValueError):
            maps.validate(denied, digest(value.encode()))


def test_reject_invalid_even_with_matching_generation(approved):
    for value in (
        envelope(b"Pagegraph"),
        envelope(b"page"),
        envelope(b"pagegraph!"),
        envelope() + "=",
        envelope()[1:],
        "withdraw",
        "a" * 32 + ".!!!",
    ):
        with pytest.raises(ValueError):
            maps.validate(value, digest(value.encode()))


def test_no_map_without_exact_base_or_clean_target(approved):
    fs = Mock()
    value = envelope()
    site = Path("/site")
    with (
        patch.object(Path, "exists", return_value=False),
        patch.object(Path, "is_symlink", return_value=False) as symlink,
    ):
        fs.read_prospective.return_value = b"other"
        with pytest.raises(ValueError):
            maps.stage(site, fs, value, digest(value.encode()), digest(b"base"))
        fs.read_prospective.return_value = b"base"
        symlink.return_value = True
        with pytest.raises(FileExistsError):
            maps.stage(site, fs, value, digest(value.encode()), digest(b"base"))
        fs.publish.assert_not_called()
        symlink.return_value = False
        maps.stage(site, fs, value, digest(value.encode()), digest(b"base"))
    assert fs.publish.call_args.args[:2] == (site / "viewer" / "maps", approved)
