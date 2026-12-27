"""Local trust primitives for a selected, isolated installation. No key discovery."""

import base64
import json
import os
import re
import sqlite3
import subprocess
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
from http.client import HTTPSConnection
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

import rfc8785
from aitm_core.providers.housekeeping import Hold

from .configured import require

LIMIT = 16 << 20
CLEAN = {"PATH": os.defpath, "LANG": "C"}


def decode(data):
    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs))
        return result

    require(len(data) <= LIMIT)
    result = json.loads(data, object_pairs_hook=unique)
    rfc8785.dumps(result)
    return result


def checked(path, expected):
    require(
        path.is_absolute()
        and path.is_file()
        and sha256(path.read_bytes()).hexdigest() == expected
    )
    return str(path)


def command(args, data=b"", env=None):
    try:
        result = subprocess.run(
            args,
            input=data,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            cwd=os.sep,
            env=env or CLEAN,
            timeout=60,
            check=False,
        )
        require(result.returncode == 0 and len(result.stdout) <= LIMIT)
        return result.stdout
    except Exception:
        raise Hold("trusted command unavailable") from None


@dataclass(frozen=True)
class Keys:
    """Raw Ed25519 public key blobs, provisioned independently of an invocation."""

    owner: str
    reader: str
    verifier: str

    def __post_init__(self):
        blobs = set()
        for key in (self.owner, self.reader, self.verifier):
            raw = base64.b64decode(key, validate=True)
            require(len(raw) == 51 and raw.startswith(b"\0\0\0\x0bssh-ed25519\0\0\0 "))
            blobs.add(raw)
        require(len(blobs) == 3)


def verify(key, role, pin, signature):
    try:
        require(
            re.fullmatch("[0-9a-f]{64}", pin)
            and role in ("read", "permit", "schedule", "fact")
        )
        with TemporaryDirectory() as tmp:
            allowed = Path(tmp) / "allowed"
            sig = Path(tmp) / "signature"
            allowed.write_text("aitm ssh-ed25519 " + key + "\n")
            sig.write_text(signature.rstrip() + "\n")
            command(
                [
                    "/usr/bin/ssh-keygen",
                    "-Y",
                    "verify",
                    "-q",
                    "-I",
                    "aitm",
                    "-n",
                    "aitm-" + role,
                    "-f",
                    str(allowed),
                    "-s",
                    str(sig),
                ],
                pin.encode(),
            )
        return True
    except Exception:
        return False


def sign_read(key, pin):
    """Reader process only. Its protected key is never a launcher input."""
    require(key.is_absolute() and re.fullmatch("[0-9a-f]{64}", pin) is not None)
    return (
        command(
            [
                "/usr/bin/ssh-keygen",
                "-Y",
                "sign",
                "-q",
                "-n",
                "aitm-read",
                "-f",
                str(key),
                "-",
            ],
            pin.encode(),
        )
        .decode()
        .strip()
    )


@dataclass(frozen=True)
class Journal:
    path: Path
    identity: str

    @classmethod
    def create(cls, path):
        """Explicit one-time setup outside dispatch. Never auto-create on open."""
        require(path.is_absolute())
        os.close(os.open(path, os.O_EXCL | os.O_CREAT | os.O_WRONLY, 0o600))
        identity = token_hex(32)
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE installation(id TEXT PRIMARY KEY)")
            db.execute("INSERT INTO installation VALUES (?)", (identity,))
            db.execute("CREATE TABLE claims(id TEXT PRIMARY KEY, record BLOB NOT NULL)")
            db.execute(
                "CREATE TABLE bindings(id TEXT PRIMARY KEY, approval TEXT UNIQUE, pin TEXT NOT NULL)"
            )
            db.execute("CREATE TABLE evidence(proof BLOB NOT NULL)")
        return cls(path, identity)

    @contextmanager
    def opened(self):
        require(
            self.path.is_absolute()
            and self.path.is_file()
            and not self.path.is_symlink()
            and self.path.stat().st_mode & 0o077 == 0
        )
        with (
            closing(sqlite3.connect(self.path.as_uri() + "?mode=rw", uri=True)) as db,
            db,
        ):
            db.execute("PRAGMA synchronous=FULL")
            require(
                db.execute("SELECT id FROM installation").fetchall()
                == [(self.identity,)]
            )
            yield db

    def insert(self, effect, permit, schedule):
        record = dict(
            effect=asdict(effect),
            fingerprint=effect.fingerprint,
            permit=asdict(permit),
            schedule=schedule,
        )
        with self.opened() as db:
            return (
                db.execute(
                    "INSERT INTO claims VALUES (?,?) ON CONFLICT(id) DO NOTHING",
                    (effect.key, rfc8785.dumps(record)),
                ).rowcount
                == 1
            )

    def row(self, key):
        with self.opened() as db:
            row = db.execute("SELECT record FROM claims WHERE id=?", (key,)).fetchone()
            return decode(row[0]) if row else None

    def binding(self, key, approval, pin, send):
        with self.opened() as db:
            if send:
                db.execute(
                    "INSERT OR IGNORE INTO bindings VALUES (?,?,?)",
                    (key, approval, pin),
                )
            require(
                db.execute(
                    "SELECT approval,pin FROM bindings WHERE id=?", (key,)
                ).fetchone()
                == (approval, pin)
            )

    def retain(self, proof):
        with self.opened() as db:
            db.execute("INSERT INTO evidence VALUES (?)", (rfc8785.dumps(proof),))


@dataclass(frozen=True)
class Credential:
    executable: Path
    checksum: str
    profile: Path

    def __post_init__(self):
        require(self.profile.is_absolute() and self.profile.is_dir())
        checked(self.executable, self.checksum)

    def _call(self, token, method, path, body, gate=None, missing=False):
        client = HTTPSConnection("api.github.com", timeout=25)
        try:
            payload = None if body is None else rfc8785.dumps(body)
            if gate:
                gate()
            client.request(
                method,
                "/" + path,
                body=payload,
                headers={
                    "Authorization": "Bearer " + token,
                    "Accept": "application/vnd.github+json",
                    "Content-Type": "application/json",
                    "User-Agent": "aitm-installed",
                },
            )
            response = client.getresponse()
            if missing and response.status == 404:
                return None
            require(200 <= response.status < 300)
            value = decode(response.read(LIMIT + 1))
            if path == "graphql":
                require(
                    isinstance(value, dict)
                    and not value.get("errors")
                    and value.get("data") is not None
                )
            return value
        finally:
            client.close()

    def request(self, account, method, path, body=None, *, gate=None, missing=False):
        try:
            require(re.fullmatch("[A-Za-z0-9-]+", account.name) is not None)
            if method != "GET" and gate is None:
                from .configured_board import _ITEM
                from .connection_reader import VIEW

                require(
                    method == "POST"
                    and path == "graphql"
                    and body["query"] in (_ITEM, VIEW)
                )
            token = (
                command(
                    [
                        checked(self.executable, self.checksum),
                        "auth",
                        "token",
                        "--hostname",
                        "github.com",
                        "--user",
                        account.name,
                    ],
                    env=CLEAN | {"GH_CONFIG_DIR": str(self.profile)},
                )
                .decode()
                .strip()
            )
            require(bool(token) and not any(c.isspace() for c in token))
            viewer = self._call(token, "GET", "user", None)
            require(
                type(viewer["id"]) is int
                and viewer["id"] == account.actor
                and viewer["login"] == account.name
            )
            return self._call(token, method, path, body, gate, missing)
        except Exception:
            raise Hold("account-bound GitHub exchange unavailable") from None
