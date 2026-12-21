"""Offline candidate only. The trusted caller authenticates every input and pin."""

import hashlib
import json
import re
from datetime import datetime

from .synthetic_map import ASSETS, SCRIPT

NOTICE = (
    "Restricted view. Children and dependencies may be omitted, even when "
    "lists are empty. Readiness is withheld."
)

PAGE = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy"
 content="default-src 'none'; script-src 'self'; connect-src 'self'; style-src 'self'; base-uri 'none'">
<title>Dependency map</title>
<link rel="stylesheet" href="style.css">
<header>
<h1>Dependency map</h1>
<strong id="age" role="status"></strong>
</header>
<main>
<p>{NOTICE}</p>
<details><summary>Public map SHA-256</summary><code>PUBLIC_DIGEST</code></details>
<div id="map">Map unavailable.</div>
</main>
<script type="module" src="map.js"></script>
</html>
"""


def _require(valid: bool) -> None:
    if not valid:
        raise ValueError("Invalid restricted candidate")


def _number(value: object) -> bool:
    return type(value) is int and 0 < value < 2**53


def _selected(values: list, ids: tuple) -> list[int]:
    _require(type(values) is list and all(map(_number, values)))
    _require(len(set(values)) == len(values))
    return sorted(set(values).intersection(ids))


def render(
    records: list[dict],
    *,
    ids: tuple[int, int, int],
    links: tuple[str, str, str],
    cutoff: str,
    expected: str,
    assets: dict[str, bytes],
) -> dict[str, bytes]:
    """Project verified v0 headers against a separately approved data digest."""
    _require(type(ids) is tuple and len(ids) == 3 and all(map(_number, ids)))
    epic, first, last = ids
    _require(epic < first < last)
    _require(
        type(links) is tuple and len(links) == 3 and all(type(v) is str for v in links)
    )
    prefix = links[0].rpartition("/")[0]
    _require(
        bool(
            re.fullmatch(
                r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_][A-Za-z0-9_.-]*/issues",
                prefix,
            )
        )
    )
    _require(
        type(cutoff) is str
        and bool(
            re.fullmatch(
                r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", cutoff
            )
        )
    )
    try:
        datetime.fromisoformat(cutoff)
    except ValueError:
        raise ValueError("Invalid cutoff") from None
    _require(type(records) is list and len(records) == 3)
    rows = []
    for record, number, link in zip(records, ids, links, strict=True):
        _require(type(record) is dict and record.get("schema") == "aitm.story/v0")
        _require(_number(record.get("id")) and record["id"] == number)
        _require(record.get("kind") == ("epic" if number == epic else "story"))
        _require(record.get("issue") == link == f"{prefix}/{number}")
        title = record.get("title")
        _require(type(title) is str and title.isprintable() and bool(title.strip()))
        parent = record.get("parent", False)
        _require(
            parent is None if number == epic else _number(parent) and parent == epic
        )
        children = _selected(record.get("children"), ids)
        blockers = _selected(record.get("blocked-by"), ids)
        _require(children == ([first, last] if number == epic else []))
        _require(blockers == ([first] if number == last else []))
        rows.append(
            dict(
                id=number,
                title=title,
                link=link,
                parent=parent,
                children=children,
                blocked_by=blockers,
            )
        )
    packet = dict(
        version="aitm.public-dependencies/v1",
        epic=epic,
        coverage=NOTICE,
        cutoff=cutoff,
        stories=rows,
    )
    data = json.dumps(
        packet,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()
    digest = hashlib.sha256(data).hexdigest()
    _require(digest == expected)
    files = {
        "map.json": data,
        "map.js": SCRIPT.encode(),
        "index.html": PAGE.replace("PUBLIC_DIGEST", digest).encode(),
    }
    for name, pin in ASSETS.items():
        payload = assets.get(name)
        _require(type(payload) is bytes and hashlib.sha256(payload).hexdigest() == pin)
        files[name] = payload
    return files
