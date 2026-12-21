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
)
from aitm_core.store.objects import Repository

from .local import check_contract
from .server import assets, server

SCHEMA = "73770cd8b93cfeff636d7572f11ecc8031202c1a8f90863b6f84aa8ea6618b1b"
type Authority = Callable[[], tuple[Repository, Pin, Profile, int, bool]]


def read_map(authorize: Authority) -> dict:
    try:
        check_contract()
        raw = json.dumps(DependencySnapshot.model_json_schema(), sort_keys=True)
        if sha256(raw.encode()).hexdigest() != SCHEMA:
            raise ValueError
        repo, pin, profile, epic, retain = authorize()
        if profile.digest() != pin.profile_digest or type(epic) is not int:
            raise ValueError
        context = dict(pin=pin.model_dump(), key=profile.key, epic=epic)
        try:
            snapshot = export_dependencies(repo, pin, profile)
        except Unavailable:
            if retain is True:
                return dict(context, snapshot=None, retain=True)
            raise
        return dict(
            context, snapshot=json.loads(snapshot.wire()), retain=retain is True
        )
    except Exception:
        return {"snapshot": None}


def dependency_server(authorize: Authority):
    """Reauthorize on every read. Retention requires explicit continued access."""
    return server({"mode": "dependencies"}, assets(), lambda: read_map(authorize))
