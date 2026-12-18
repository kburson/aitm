# Rehearse a private AITM build on macOS

From the root of a clean, trusted local checkout at the reviewed commit, use Python 3.13 and uv with access to pinned build requirements. Keep the previous working aitm launcher in ~/.local/bin.

```sh
uv run --locked --python 3.13 python tools/qualification/self_adoption.py
```

Each run creates a private directory under `~/.local/share/aitm/project-builds/<commit>`. Record the printed path privately. A successful run leaves manifest.json with the commit and tree, wheel hashes, dependency inventory, interpreter and imports, previous launchers and Usage roots. Keep it local. The probe validates the shipped Done entry workflow and both supported registry placements and exercises CLI startup. The simulated interruption and restore touch only scratch symlinks. There is no live activation. Disregard any incomplete directory without a manifest and repeat from a clean checkout.
