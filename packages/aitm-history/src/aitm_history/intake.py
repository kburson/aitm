"""Scoped M7 acquisition. A trusted coordinator supplies authenticated read-only pages."""

import re
from copy import deepcopy
from hashlib import sha256
from importlib.metadata import version

from aitm_github.source import (
    NAME,
    REPO_ID,
    Predicate,
    Selection,
    _record,
    digest,
    positive,
    require,
    timestamp,
    verify_receipt,
)

CORE = "83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df"
ADAPTER = "a91c289966ef557ccb4cf51e55efdd5f5cee58e3b942c7864286274cc188559c"
RECEIPT = "4186a00eeb227793de26fe9ec5af70ea3727d61b10aa514e19980a245e633a53"
REVISION = "a7d9041914111f41318892b05c3bace4f34d88f1"
TREE = "58e0e973227da091264e0688548ef3d0239ba0fa"
PRED = Predicate("timing-log", contains=("Timing Log",))
ISSUES = "/issues?state=all&sort=created&direction=asc&per_page=100&page="
SCHEMA = "aitm.history.capture/v1"


def handoff(proof, core, adapter):
    installed()
    require(version("aitm-core") == version("aitm-github") == "0.1.0")
    require(sha256(core).hexdigest() == CORE and sha256(adapter).hexdigest() == ADAPTER)
    selection = Selection(
        NAME, REPO_ID, (2171,), "2026-12-15T03:50:00Z", PRED, page_size=1
    )
    require(verify_receipt(proof, RECEIPT, selection, REVISION, ADAPTER, TREE))
    return dict(
        core=CORE, adapter=ADAPTER, receipt=RECEIPT, revision=REVISION, tree=TREE
    )


def record(row, n, issue, comment, cutoff):
    meta, _ = _record(row, issue, n, True, comment)
    require(meta["created_at"] <= cutoff)
    meta["after_cutoff"] = meta["updated_at"] > cutoff
    return dict(meta=meta, body=row["body"], digest=digest(meta))


def _proof(p, path, more):
    require(
        p["path"] == path
        and p["more"] is more
        and re.fullmatch("[0-9a-f]{64}", p["sha256"])
    )


def _comments(n, j):
    return f"/issues/{n}/comments?per_page=100&page={j}"


def _pages(get, path):
    for i in range(1, 10001):
        rows, p = get(path(i))
        require(
            type(rows) is list
            and len(rows) <= 100
            and (not p["more"] or len(rows) == 100)
        )
        _proof(p, path(i), p["more"])
        yield rows, p
        if not p["more"]:
            return
    raise ValueError("pagination limit")


def capture(cutoff, before, get):
    """get(relative_path) returns decoded response and exact page proof. Discard unselected text."""
    installed()
    timestamp(cutoff)
    repo, proof = get("")
    require(
        repo["id"] == REPO_ID and repo["full_name"] == NAME and repo["private"] is False
    )
    identity = dict(name=NAME, id=REPO_ID, cutoff=cutoff, proof=proof)
    pages = []
    comments = {}
    _inventory(before, cutoff)
    for rows, p in _pages(get, lambda i: ISSUES + str(i)):
        reduced = []
        listed = []
        for row in rows:
            v = {
                k: row[k]
                for k in ("id", "number", "comments", "created_at", "updated_at")
            }
            v["pr"] = "pull_request" in row
            listed.append(v)
            if v["pr"] or v["created_at"] > cutoff:
                continue
            n = v["number"]
            reduced.append(record(row, n, v["id"], False, cutoff))
            parts = []
            for entries, cp in _pages(get, lambda j: _comments(n, j)):
                ids = []
                selected = []
                for entry in entries:
                    if timestamp(entry["created_at"]) > cutoff:
                        continue
                    r = record(entry, n, v["id"], True, cutoff)
                    ids.append(entry["id"])
                    if PRED.matches(entry):
                        selected.append(r)
                parts.append(
                    dict(
                        proof=cp,
                        ids=ids,
                        records=selected,
                        excluded=len(entries) - len(ids),
                    )
                )
            comments[str(n)] = parts
        pages.append(dict(proof=p, records=reduced, inventory=listed))
    _reconcile(before, pages, before, cutoff)
    return dict(
        schema=SCHEMA,
        identity=identity,
        before=deepcopy(before),
        pages=pages,
        comments=comments,
    )


def combine(data, after, cross):
    bundle = data | dict(after=after, cross=cross)
    validate(bundle)
    return bundle


def _check_record(r, v, cutoff, comment):
    m = r["meta"]
    require(
        m["number"] == v["number"]
        and m["issue_id"] == v["id"]
        and m["repository_id"] == REPO_ID
    )
    row = dict(
        m,
        id=m["comment_id"] if comment else m["issue_id"],
        body=r["body"],
        html_url=m["url"],
        user={"id": m["actor_id"]},
    )
    if comment:
        row["issue_url"] = f"https://api.github.com/repos/{NAME}/issues/{v['number']}"
        require(PRED.matches(row))
    else:
        require(all(row[k] == v[k] for k in ("created_at", "updated_at")))
        row["labels"] = [{"name": s} for s in m["labels"]]
    require(record(row, v["number"], v["id"], comment, cutoff) == r)


def _inventory(rows, cutoff):
    require(
        rows
        and all(
            positive(v["id"])
            and positive(v["number"])
            and type(v["pr"]) is bool
            and type(v["comments"]) is int
            and v["comments"] >= 0
            and timestamp(v["created_at"]) <= timestamp(v["updated_at"])
            for v in rows
        )
    )
    for key in ("number", "id"):
        require(len(set(v[key] for v in rows)) == len(rows))
    return [v for v in rows if v["created_at"] <= cutoff]


def _reconcile(before, pages, after, cutoff):
    listed = []
    for i, page in enumerate(pages):
        batch = page["inventory"]
        require(0 < len(batch) <= 100 and (len(batch) == 100 or i == len(pages) - 1))
        listed.extend(batch)

    def scoped(rows):
        return [
            {k: v[k] for k in ("number", "id", "created_at", "pr")} if v["pr"] else v
            for v in _inventory(rows, cutoff)
        ]

    require(scoped(before) == scoped(listed) == scoped(after))
    stable = {}
    numbers = {}
    for v in before + listed + after:
        identity = (v["number"], v["created_at"], v["pr"])
        require(
            stable.setdefault(v["id"], identity) == identity
            and numbers.setdefault(v["number"], v["id"]) == v["id"]
        )
    return _inventory(listed, cutoff)


def _validate(b):
    identity = b["identity"]
    cutoff = timestamp(identity["cutoff"])
    require(
        b["schema"] == SCHEMA and identity["name"] == NAME and identity["id"] == REPO_ID
    )
    _proof(identity["proof"], "", False)
    before = b["before"]
    inventory = _reconcile(before, b["pages"], b["after"], cutoff)
    expected = {str(v["number"]) for v in inventory if not v["pr"]}
    require(expected and expected == set(b["cross"]) == set(b["comments"]))
    pages = b["pages"]
    seen = set()
    drift = []
    for i, page in enumerate(pages):
        _proof(page["proof"], ISSUES + str(i + 1), i + 1 < len(pages))
        batch = [
            v for v in page["inventory"] if not v["pr"] and v["created_at"] <= cutoff
        ]
        for v, r in zip(batch, page["records"], strict=True):
            _check_record(r, v, cutoff, False)
            n = v["number"]
            parts = b["comments"][str(n)]
            require(parts)
            ids = []
            for j, part in enumerate(parts):
                more = j + 1 < len(parts)
                _proof(part["proof"], _comments(n, j + 1), more)
                excluded = part.get("excluded", 0)
                require(type(excluded) is int and excluded >= 0)
                count = len(part["ids"]) + excluded
                require(count <= 100 and (not more or count == 100))
                for cid in part["ids"]:
                    require(positive(cid) and cid not in seen)
                    seen.add(cid)
                    ids.append(cid)
                selected = set()
                for c in part["records"]:
                    _check_record(c, v, cutoff, True)
                    cid = c["meta"]["comment_id"]
                    require(cid in part["ids"] and cid not in selected)
                    selected.add(cid)
            other = b["cross"][str(n)]
            require(
                other["issue_id"] == v["id"]
                and other["total"] == len(ids)
                and sorted(other["ids"]) == sorted(ids)
            )
            if len(ids) != v["comments"]:
                drift.append(n)
    return drift


def validate(bundle):
    try:
        return _validate(bundle)
    except (TypeError, KeyError, IndexError, AttributeError, ValueError, OverflowError):
        raise ValueError("invalid or incomplete capture") from None


# Hash the sorted map of relative package files to SHA-256, derived from the
# independently pinned wheels, excluding generated interpreter bytecode.
PACKAGES = {
    "aitm_core": "bdc5e83c694af8048b34e696e5470a4b98de78dbb03dea7cd8ad30dd4d5eaffa",
    "aitm_github": "096816e11bc4d7e3d73ba7fac0567d13e1391440708c89e0a6ad9a86add51a64",
}


def installed():
    import json
    from importlib import import_module
    from importlib.metadata import distribution
    from pathlib import Path

    for name, expected in PACKAGES.items():
        package = distribution(name).locate_file(name)
        require(
            version(name) == "0.1.0"
            and Path(import_module(name).__file__).parent.resolve() == package.resolve()
        )
        hashes = {
            str(p.relative_to(package.parent)): sha256(p.read_bytes()).hexdigest()
            for p in package.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        }
        require(
            sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest() == expected
        )
