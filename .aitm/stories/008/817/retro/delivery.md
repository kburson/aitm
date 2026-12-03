# Delivery sign-off

- Landed directly as `6556fd8411589d074c7091f144ebee1a258e0ae8` with tree `f7cd1b1e80bc3dd4276656722aca973bdafb2856`.
- Independent source review, signed candidate CI and the [exact trunk run](https://github.com/kburson/aitm/actions/runs/47109775384) passed.

The selected workspace filesystem owns binding record reads, enumeration and publication. Existing native coverage verifies atomic publication, ordered durability and confined authority. The workflow roundtrip uses only the selected fake.

## Agent Cost

| Scope | Cached input | New input | Output | Actual engagement | Coverage |
| --- | ---: | ---: | ---: | --- | --- |
| Implementation | 8,407,296 | 16,753 | 6,313 | 0:02:53 turn elapsed | Codex turn `01a23bd8-befd-75a3-b5e6-b8142e709999` |
| Implementation | 10,272,128 | 50,714 | 11,823 | 0:05:04 turn elapsed | Codex turn `01a23bdb-887d-7151-847c-ec4771fc7556` |
| Review | 1,149,696 | 17,714 | 2,915 | 0:01:25 turn elapsed | Codex turn `01a23bdb-9cf5-7692-b739-5527a1ca228a` |
| Review | 534,528 | 5,775 | 935 | 0:00:28 turn elapsed | Codex turn `01a23be0-70cb-7370-b8af-f0600abc5028` |
| **Measured subtotal** | **20,363,648 | 90,956 | 21,986** | 0:09:52 summed turn elapsed | Dedicated turns only |
| Additional review, coordination and delivery | Unknown | Unknown | Unknown | Unknown | Partial attribution across shared turns |

Original session counts reconcile per-model usage records with the dedicated turn totals. Elapsed time includes worktree commands and local test waits.
