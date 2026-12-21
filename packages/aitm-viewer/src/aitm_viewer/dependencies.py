"""Private loopback adapter. Only trusted operator code supplies the authority."""

import json
from collections.abc import Callable
from hashlib import sha256

from aitm_core.dependency_export import (
    DependencySnapshot,
    Pin,
    Profile,
    Unavailable,
    export_dependencies,
    repository_digest,
)
from aitm_core.store.objects import Repository

from .local import check_contract
from .server import assets, server

SCHEMA = "73770cd8b93cfeff636d7572f11ecc8031202c1a8f90863b6f84aa8ea6618b1b"
type Authority = Callable[[], tuple[Repository, Pin, Profile, int, bool]]


def _grant(authorize: Authority):
    repo, pin, profile, epic, retain = authorize()
    pin = Pin.model_validate(pin)
    profile = Profile.model_validate(profile)
    if (
        repository_digest(repo.identity) != pin.repository
        or profile.digest() != pin.profile_digest
        or type(epic) is not int
        or not 0 < epic < 2**53
        or type(retain) is not bool
    ):
        raise ValueError
    return repo, (pin, profile, epic, retain)


def _response(authorize: Authority) -> bytes:
    """Check the grant again after all source reads and response encoding."""
    try:
        check_contract()
        raw = json.dumps(DependencySnapshot.model_json_schema(), sort_keys=True)
        if sha256(raw.encode()).hexdigest() != SCHEMA:
            raise ValueError
        repo, grant = _grant(authorize)
        pin, profile, epic, retain = grant
        try:
            snapshot = export_dependencies(repo, pin, profile)
        except Unavailable:
            if not retain:
                raise
            payload = None
        else:
            payload = json.loads(snapshot.wire())
        body = json.dumps(
            dict(
                pin=pin.model_dump(),
                key=profile.key,
                epic=epic,
                snapshot=payload,
                retain=retain,
            ),
            allow_nan=False,
        ).encode()
        _, current = _grant(authorize)
        if current == grant:
            return body
    except Exception:
        # Authority and store errors may contain private source data.
        pass
    return b'{"snapshot": null}'


def read_map(authorize: Authority) -> dict:
    return json.loads(_response(authorize))


def dependency_server(authorize: Authority):
    """Serve private maps with a repeatable, read-only authority callback."""
    return server({"mode": "dependencies"}, assets(), lambda: _response(authorize))
