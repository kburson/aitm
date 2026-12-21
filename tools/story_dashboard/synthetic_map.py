"""Build an in-memory synthetic rehearsal only. No real-data or hosting path."""

import hashlib
import json

# Installed Viewer 0.1.0. Only the graph module closure and its stylesheet.
ASSETS = {
    "board.js": "63fd8ce4b33b45a9d1d9f8f10b91112b243a8a0e61ee7d1e9863f81d86f7ace6",
    "dependency-exploration.js": "8648e0d84f7648e63db02aaefef4abae4d8d677608f91284c61b315dcecf804f",
    "dependency-graph.js": "0294392bc020a220a5599f56e0b8f523d34e7e04ab52f6c987f7bfeeb832994d",
    "dependency-projection.js": "a748ffaba4259d7c07c709869ba03e916ec06b7bac384efe2c352ed310ed8dff",
    "dependency-view.js": "0f4ab8a8f6d7814986a6c39be1948a8df0f0c92f9a2fe6280f15c22a556894c2",
    "dom.js": "67d561e89e3c8b4e6c6084209a1413b56127c9ca4968123ec1051e543bbacc9a",
    "hierarchy.js": "44a6e59b7ee0c594950e6c30e3c2cfa8c4eaf35c6bd87a53170bc13df3444ac0",
    "style.css": "eeaec69190132f9798298279af3e6ffc2cabd27a690e445ec2205d95edee0268",
}

# This is the fixture release clock, deliberately independent of the Git clock.
CUTOFF = "2026-12-21T20:00:00Z"


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def project(snapshot: dict) -> bytes:
    """Require the exact synthetic projection from a caller-verified Core snapshot."""
    rows = [
        dict(
            id=i,
            title=f"limited {i}",
            parent=None if i == 1 else 1,
            link="https://github.com/synthetic-scope/map-fixture/issues/2"
            if i == 2
            else None,
            children=[2, 3, 4] if i == 1 else [],
            blocked_by={3: [2], 4: [2, 3]}.get(i, []),
        )
        for i in range(1, 5)
    ]
    expected = dict(
        version="aitm.private-dependencies/v1",
        lifecycle="core.native-events/v1",
        profile_key="limited-v1",
        unresolved=[],
        stories=[
            dict(
                row,
                incoming="restricted",
                outgoing="restricted",
                blockers_incomplete=False,
            )
            for row in rows
        ],
    )
    # Compare serialized values so that True and 1.0 cannot stand in for ID 1.
    admitted = {k: v for k, v in snapshot.items() if k not in ("pin", "cutoff")}
    if _canonical(admitted) != _canonical(expected):
        raise ValueError("Unexpected synthetic map")
    return _canonical(
        dict(version="synthetic-map/v1", cutoff=CUTOFF, epic=1, stories=rows)
    )


def render(snapshot: dict, assets: dict[str, bytes]) -> dict[str, bytes]:
    """Return a fresh, closed inventory. Never copy the installed private app."""
    data = project(snapshot)
    digest = hashlib.sha256(data).hexdigest()
    files = {}
    for name, pin in ASSETS.items():
        if name not in assets or hashlib.sha256(assets[name]).hexdigest() != pin:
            raise ValueError("Unexpected Viewer asset")
        files[name] = assets[name]
    return {
        **files,
        "map.json": data,
        "map.js": SCRIPT.encode(),
        "index.html": PAGE.replace("PUBLIC_DIGEST", digest).encode(),
    }


PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy"
 content="default-src 'none'; script-src 'self'; connect-src 'self'; style-src 'self'; base-uri 'none'">
<title>Synthetic dependency map</title>
<link rel="stylesheet" href="style.css">
<header>
<h1>Synthetic dependency map</h1>
<strong id="age" role="status"></strong>
</header>
<main>
<p>Restricted coverage. Every story may have additional dependencies. Readiness is withheld.</p>
<details><summary>Public map SHA-256</summary><code>PUBLIC_DIGEST</code></details>
<div id="map">Map unavailable.</div>
</main>
<script type="module" src="map.js"></script>
</html>
"""

SCRIPT = """import {projectDependencyMap} from './dependency-projection.js'
import {mapView} from './dependency-view.js'

const root = document.querySelector('#map')
const age = document.querySelector('#age')
try {
  const response = await fetch('./map.json', {redirect:'error', credentials:'omit', cache:'no-store'})
  if (!response.ok) throw Error()
  const bytes = await response.arrayBuffer()
  const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))
  const hex = Array.from(digest, b => b.toString(16).padStart(2, '0')).join('')
  if (hex !== document.querySelector('code').textContent) throw Error()
  const data = JSON.parse(new TextDecoder().decode(bytes))
  const rows = new Map(data.stories.map(row =>
    [row.id, {...row, incoming:'restricted', outgoing:'restricted'}]))
  const map = projectDependencyMap({rows}, data.epic)
  function show(epic, child) {
    if (epic === data.epic) mapView(root, map, child, () => {}, show)
  }
  show(data.epic)
  const expiry = Date.parse(data.cutoff) + 86400000
  function update() {
    const remaining = expiry - Date.now()
    age.textContent = (remaining < 0 ? 'Stale' : 'Released') + ' · ' + data.cutoff
    if (remaining >= 0) setTimeout(update, Math.min(remaining + 1, 60000))
  }
  update()
} catch {
  root.textContent = 'Map unavailable.'
}
"""
