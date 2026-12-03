# Local Linux Git witness roster

These measurements use exact landed trunk `a535d8aabd62f43103848d072d90d19b025cb6a3`, tree `e0c8935a9d93be0df83a7979cc984a8b82f3f4cb`, with separately calibrated unprivileged observers in a disposable Linux arm64 container. The two selected Git builds are pinned by the observer before and after each receipt. The stand-alone G11 witness also measured nine starts directly on the exact landed commit with distro Git 2.43.0, including six setup starts, three call starts, six descendants and zero teardown starts.

| Witness | Git version | Starts | Git descendants | Receipt |
| --- | --- | ---: | ---: | --- |
| G01 pinned Core object reads | 2.51.2 | 6 | 0 | Observed |
| G02 linked checkout and atomic updates | 2.51.2 | 7 | 1 | Observed |
| G03 file observation and fetch | 2.51.2 | 9 | 3 | Observed |
| G04 native patch replay | 2.51.2 | 2 | 0 | Observed |
| G05 Usage pinned input | 2.51.2 | 7 | 0 | Observed |
| G06 Usage leased file publication | 2.51.2 | 9 | 5 | Observed |
| G07 TIA pinned object reads | 2.51.2 | 8 | 0 | Observed |
| G08 dashboard tree paths and exact bytes | 2.51.2 | 8 | 0 | Observed |
| G09 trusted CI tree and index | 2.43.0 | 9 | 0 | Observed from the adapter’s existing distro Git selection |
| G11 Core leased file publication, stale rejection and winner readback | 2.51.2 | 9 | 6 | Observed |
| R02 configured Git hook chain | 2.43.0 | — | — | Native test passed. Formal observer refused a successful relative exec. |

The ten observed receipts above contain 74 starts, counted once per listed witness. This is a partial scan across two local Git installations, not the complete required-host aggregate. The attempted G09 receipt on the 2.51.2-selected observer refused the adapter’s separate distro Git executable. R02’s disposable process trace identified the successful relative exec as the configured `custom hooks/pre-push`. The observer cannot currently resolve that path in the tracee’s checkout and prove executable custody across the child lifecycle. Preserve the relative native hook contract and treat qualification as incomplete, including on any host without complete observation. The hosted exact G11 evidence is independent of this experiment. [Hosted Linux file-transport receipts](https://github.com/kburson/aitm/actions/runs/47107005636).

The Darwin host is macOS 26.6.2. Apple’s documented descendant-scoped Endpoint Security observer requires macOS 27 and an Apple-granted client entitlement. No compatible entitled observer was available on this host. [Apple descendant-client documentation](https://developer.apple.com/documentation/endpointsecurity/es_new_descendants_client%28_%3A_%3A%29?changes=_4).

On the same exact landed commit, the distro Git 2.43.0 calibrated observer ran 1,876 Core unit nodes, recording zero Git starts and zero failed execs across the complete observed command. Usage and tooling workflow-start verification remains separate.

## Exact landed reductions

The calibrated local arm64 observer on distro Git 2.43.0 measured G08 at five starts and G09 at six starts on landed `2153e03a411ca45c3916995caf3f50cba934f480`, with zero Git descendants in both. Native mode, binary/path and refusal assertions passed. The G07 native TIA observer measured seven starts and zero Git descendants on the exact landed `4cd48dc249a38c255efcb0adcaea960d5b6879e9` with selected Git 2.51.2. Each receipt uses the exact identified checkout and its own calibrated executable. These receipts supersede the individual older measurements for the corresponding operation.
