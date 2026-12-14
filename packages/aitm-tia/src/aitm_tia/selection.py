"""Resolve the reverse dependency closure without executing any test."""

from dataclasses import dataclass
from hashlib import sha256
from typing import Literal

from .inputs import load


@dataclass(frozen=True)
class Decision:
    mode: Literal["selected", "full"]
    obligations: tuple[str, ...]
    reason: str
    digest: str
    base: str | None = None
    tree: str | None = None
    request: str | None = None


def closure(roots, edges):
    seen = set()
    pending = list(roots)
    while pending:
        path = pending.pop()
        if path not in seen:
            seen.add(path)
            pending.extend(edges.get(path, ()))
    return seen


def select(data: bytes, pin: str) -> Decision:
    digest = sha256(data).hexdigest()
    try:
        proof = load(data, pin)
    except (ValueError, RecursionError):
        reason = "stale pin" if digest != pin else "invalid or unsupported evidence"
        return Decision("full", (), reason, digest)

    identity = (digest, proof.base, proof.tree, proof.request)

    def full(reason):
        return Decision("full", tuple(proof.inventory), reason, *identity)

    if proof.uncertainty:
        return full(proof.uncertainty[0][:300])

    # Even a branch off an owned path may end in an unowned cycle.
    affected = closure(proof.changes, proof.readers)
    reverse = {}
    for path in affected:
        for reader in proof.readers.get(path, ()):
            reverse.setdefault(reader, []).append(path)
    if affected - closure(proof.owners, reverse):
        return full("unbounded dependency")

    required = set(proof.mandatory)
    for path in affected:
        required.update(proof.owners.get(path, ()))
    if not required:
        return full("empty selection")
    ordered = tuple(item for item in proof.inventory if item in required)
    return Decision(
        "selected", ordered, "bounded impact and mandatory controls", *identity
    )
