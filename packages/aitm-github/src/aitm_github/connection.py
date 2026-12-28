"""One installed primary invocation. Trusted bootstrap inputs come from outside the checkout."""

import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from secrets import token_hex
from time import time

import rfc8785
from aitm_core.models.common import LocalOutcome
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import Repository

from .configured import _SCHEMA, Destination, Effect, Permit, Route, require, text
from .connection_trust import (
    CLEAN,
    Credential,
    Journal,
    Keys,
    checked,
    command,
    decode,
    verify,
)
from .source import digest, positive


@dataclass(frozen=True)
class Local:
    destination: Destination
    keys: Keys | None
    primary: Credential
    reader: Path
    reader_hash: str
    journal: Journal
    active_file: Path
    remote_url: str
    revision: str

    def coordinates(self):
        return [
            asdict(self.destination),
            str(self.primary.executable),
            self.primary.checksum,
            str(self.primary.profile),
            str(self.reader),
            self.reader_hash,
            str(self.journal.path),
            self.journal.identity,
            str(self.active_file),
            self.remote_url,
            self.revision,
        ]

    def resolve(self):
        d = self.destination
        anchor, _ = _active_installation(Repository(Path.cwd(), d.planning_ref))
        require(d.matches(anchor))
        urls = {
            prefix + d.repository + suffix
            for prefix in (
                "git@github.com:",
                "https://github.com/",
                "ssh://git@github.com/",
            )
            for suffix in ("", ".git")
        }
        require(self.remote_url in urls)
        for remote in {anchor.code_remote, d.remote}:
            require(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", remote) is not None)
            for flags in ([], ["--push"]):
                result = subprocess.run(
                    ["/usr/bin/git", "remote", "get-url", *flags, "--all", remote],
                    cwd=anchor.repository.root,
                    env=CLEAN
                    | {"GIT_ALLOW_PROTOCOL": "file", "GIT_NO_LAZY_FETCH": "1"},
                    capture_output=True,
                    check=True,
                    timeout=10,
                )
                require(result.stdout.decode().splitlines() == [self.remote_url])
        check = preflight_policy(anchor, cached=True)
        policy = check.policy
        require(
            check.outcome == LocalOutcome.COMPLETED
            and policy is not None
            and policy.revision == self.revision
            and policy.source.digest == d.policy
            and policy.workflow.digest == d.workflow
        )
        return anchor, policy


@dataclass(frozen=True)
class Schedule:
    identity: str
    operation: str
    start: int
    end: int
    basis: str
    action: str
    parent: int | None
    leaf: int | None
    effects: tuple[tuple[Effect, Permit], ...] = ()

    def pin(self, local):
        return digest(["aitm-schedule/v1", local.coordinates(), asdict(self)])


class LocalRoute(Route):
    def __post_init__(self):
        super().__post_init__()
        require(
            self.role == "primary"
            and isinstance(self.operator, Connection)
            and self.destination == self.operator.local.destination
            and self.operation == self.operator.schedule.operation
        )

    def _read(self, request):
        op = self.operator
        if not op.unsigned_closure:
            return super()._read(request)
        self.active()
        nonce = token_hex(16)
        packet = [digest(asdict(self.destination)), self.operation, request, nonce]
        result = decode(
            command(
                [checked(op.local.reader, op.local.reader_hash)], rfc8785.dumps(packet)
            )
        )
        require(isinstance(result, dict) and result["nonce"] == nonce)
        self.active()
        op.local.journal.retain([packet, result["value"], op.pin])
        return result["value"]

    def _send(self, *args, **kw):
        op = self.operator
        require(not op.sending)
        op.sending = True
        try:
            return super()._send(*args, **kw)
        finally:
            op.armed = None
            op.sending = False


class Connection:
    """Single-use, serialized, approved invocation of the installed Route contract."""

    def __init__(self, local: Local, schedule: Schedule, signature: str | None, action):
        d = local.destination
        s = schedule
        require(
            d.bot is not None
            and d.bot.actor == d.reader
            and d.reader != d.primary.actor
        )
        require(
            text(s.identity)
            and text(s.operation)
            and s.action == digest(action)
            and text(s.basis)
        )
        require(s.parent is None or positive(s.parent))
        require(
            s.leaf is None
            or (s.parent is not None and positive(s.leaf) and s.leaf != s.parent)
        )
        self.local = local
        self.signoff = isinstance(action, dict) and action.get("mode") == "signoff"
        self._anchor = None
        self.schedule = s
        self.pin = s.pin(local)
        self.unsigned_closure = (
            signature is None
            and isinstance(action, dict)
            and action.get("mode") in ("signoff", "audit")
        )
        if self.unsigned_closure:
            require(not s.effects)
        else:
            require(
                local.keys is not None
                and text(signature)
                and verify(local.keys.owner, "schedule", self.pin, signature)
            )
        self.armed = None
        self.sending = False
        self.bundle = {}
        self.cached = {}
        self.route = LocalRoute(d, self, s.operation, "primary")
        self.route.active()
        require(self.installation().repository.tip().revision == s.basis)
        for effect, permit in s.effects:
            require(
                effect.destination == d
                and effect.actor == d.primary
                and effect.operation == s.operation
                and effect.key not in self.bundle
                and effect.fingerprint == permit.fingerprint
                and positive(permit.expires)
                and time() < permit.expires <= s.end
                and self.verify(
                    "permit",
                    digest(["permit", effect.fingerprint, permit.expires]),
                    permit.signature,
                )
            )
            self.bundle[effect.key] = (effect, permit)

    def _live(self):
        s = self.schedule
        require(
            self.pin == s.pin(self.local)
            and type(s.start) is int
            and type(s.end) is int
            and s.start <= time() < s.end
            and self.local.active_file.is_absolute()
            and self.local.active_file.read_text().strip() == self.pin
        )

    def current(self):
        self._live()
        return self.local.destination

    def installation(self):
        self._live()
        if not self.signoff:
            return self.local.resolve()[0]
        # One invocation has a single installation and a single publication.
        if self._anchor is None:
            self._anchor = self.local.resolve()[0]
        return self._anchor

    def active(self, destination, operation, actor):
        self._live()
        return (
            destination == self.local.destination
            and operation == self.schedule.operation
            and actor == destination.primary
        )

    def verify(self, role, pin, signature):
        self._live()
        require(role in ("read", "permit"))
        key = self.local.keys.reader if role == "read" else self.local.keys.owner
        return verify(key, role, pin, signature)

    def observe(self, destination, operation, request, nonce):
        require(self.active(destination, operation, destination.primary))
        packet = [digest(asdict(destination)), operation, request, nonce]
        value, signature = decode(
            command(
                [checked(self.local.reader, self.local.reader_hash)],
                rfc8785.dumps(packet),
            )
        )
        if request[0] == "issuance":
            pin = digest(
                [asdict(destination), operation, destination.reader, request, nonce]
            )
            require(
                value is True
                and self.verify("read", digest(["read", pin, value]), signature)
            )
            self.local.journal.retain([packet, value, signature, self.pin])
        if request[0] == "receipt":
            _, key, fp, actor, body, _ = request
            row = self.local.journal.row(key)
            require(
                value is True
                and row is not None
                and row["fingerprint"] == fp == digest(row["effect"])
                and row["effect"]["key"] == key
                and row["effect"]["request"] == body
                and row["effect"]["actor"]["actor"]
                == actor
                == destination.primary.actor
                and digest(row["effect"]["destination"]) == digest(asdict(destination))
            )
            pin = digest(
                [asdict(destination), operation, destination.reader, request, nonce]
            )
            require(self.verify("read", digest(["read", pin, value]), signature))
            self.local.journal.retain([packet, value, signature, self.pin])
        return value, signature

    def permit(self, effect):
        require(effect.actor == self.current().primary)
        require(self.bundle.get(effect.key, (None,))[0] == effect)
        permit = self.bundle[effect.key][1]
        self.cached[effect.key] = (effect, permit)
        return permit

    def exclusive(self, effect):
        return self.route.read(("exclusive", self.pin, effect.fingerprint)) is True

    def lookup(self, key):
        self._live()
        row = self.local.journal.row(key)
        if row is None:
            return None
        require(
            row["effect"]["key"] == key and row["fingerprint"] == digest(row["effect"])
        )
        return row["fingerprint"]

    def consume(self, key, fingerprint):
        self._live()
        require(self.sending and self.armed is None and key in self.cached)
        effect, permit = self.cached.pop(key)
        require(
            effect.actor == self.current().primary
            and effect.fingerprint == fingerprint
            and self.bundle[key] == (effect, permit)
            and time() < permit.expires
            and self.exclusive(effect)
        )
        if not self.local.journal.insert(effect, permit, self.pin):
            return False
        self.armed = key
        return True

    def exchange(self, actor, method, path, body):
        d = self.current()
        require(actor == d.primary)
        if (method, path, body) == ("GET", "repos/" + d.repository, None) or (
            method,
            path,
            body,
        ) == (
            "POST",
            "graphql",
            dict(query=_SCHEMA, variables=dict(project=d.project)),
        ):
            return self.local.primary.request(
                actor, method, path, body, gate=self._live
            )
        key, self.armed = self.armed, None
        require(self.sending and key is not None)
        effect, permit = self.bundle[key]
        from .configured_board import _ADMIT, _SELECT, SET

        root = "repos/" + d.repository + "/issues"
        allowed = {
            str(n) for n in (self.schedule.parent, self.schedule.leaf) if n is not None
        }
        request = decode(rfc8785.dumps(body))
        if path == "graphql":
            require(method == "POST" and request["query"] in (_ADMIT, _SELECT, SET))
            if request["query"] != _SELECT:
                require(request["variables"]["project"] == d.project)
        elif method == "PATCH":
            require(
                path in {root + "/" + n for n in allowed}
                and request == {"state": "closed", "state_reason": "completed"}
            )
        else:
            require(
                method == "POST"
                and (
                    path == root
                    or (
                        len(allowed) == 2
                        and path
                        == root + "/" + str(self.schedule.parent) + "/sub_issues"
                    )
                )
            )

        def gate():
            require(
                self.active(d, effect.operation, actor)
                and effect.actor == actor
                and effect.destination == d
                and effect.key == key
                and permit.fingerprint == effect.fingerprint
                and effect.request == digest([method, path, request])
                and self.local.journal.row(key)
                == decode(
                    rfc8785.dumps(
                        dict(
                            effect=asdict(effect),
                            permit=asdict(permit),
                            fingerprint=effect.fingerprint,
                            schedule=self.pin,
                        )
                    )
                )
            )
            require(self.exclusive(effect))
            self.route.active()
            require(time() < permit.expires)

        gate()
        return self.local.primary.request(actor, method, path, request, gate=gate)
