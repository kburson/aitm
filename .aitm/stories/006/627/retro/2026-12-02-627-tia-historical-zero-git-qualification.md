# Historical TIA report fixture qualification

The three historical report cases retain their pinned object identities, exact materialized content, real fresh Python CLI behavior, and import restrictions. Matched pytest time went from 31.79 seconds with 34 direct and 4 descendant Git starts to a median of 2.25 seconds and zero Git starts. Comparable TIA production coverage moved from 784 to 761 of 3,848 lines and from 204 to 194 of 1,178 branches. The decrease is confined to the native bounded Git pipe in snapshot.py. The exact historical cases also passed with network disabled and installed Git blocked on Linux. [Local evidence](https://github.com/kburson/aitm/blob/c848ef30f2b3b3f86ca338c1be4ee2fc3488562f/.aitm/stories/006/627/retro/2026-12-02-627-tia-historical-local.md)

Exact draft 89d1ccadd25668d8c94f460a2ab1ad27a424081a against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge ec6eae96d7f913b859fdf83c838662f222d404b7 and tree b0880f7f72b1906750565b88dc380dea992ac311. Hosted repository, Core, effort portability and Windows checks passed. Independent exact Grok 4.7 source review and the trusted verifier passed. Hosted Core collected 1,494 unit and 16 integration cases. Usage collected 1,654 unit and 132 integration cases. [Repository CI](https://github.com/kburson/aitm/actions/runs/46836722747) · [Core CI](https://github.com/kburson/aitm/actions/runs/46836722842) · [Effort portability](https://github.com/kburson/aitm/actions/runs/46836722802) · [Windows wheel](https://github.com/kburson/aitm/actions/runs/46836722749)

#627 stays Dev and #628 stays draft while C71 and TIA controls exceed the full-suite launch budget.

- [Hosted readback](../attachments/2026-12-02-627-tia-historical-qualification/tia-historical-hosted.json)
- [Independent exact source review](../attachments/2026-12-02-627-tia-historical-qualification/tia-historical-source-review.json)
- [Trusted verification](../attachments/2026-12-02-627-tia-historical-qualification/tia-historical-verifier.json)
- [Linux historical test evidence](../attachments/2026-12-02-627-tia-historical-qualification/platform-local-linux-historical.json)
- [UTC engagement and waits](../attachments/2026-12-02-627-tia-historical-qualification/tia-historical-engagement.json)
