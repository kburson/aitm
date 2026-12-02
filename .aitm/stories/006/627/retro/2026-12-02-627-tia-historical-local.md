# Historical TIA report exact fixture measurements

The three historical working-tree report cases keep the original pinned objects, materialize exact committed files in test scratch, and drive the real report CLI in a fresh Python interpreter. The test fixture supplies Git responses to the production repository seam. The fixture opens local history read-only and validates the raw commit and tree identities. No checkout archive is committed. The tests retain the expected historical path counts, prior bytes, unchanged HEAD, unrelated staged-only commit refusal, and import boundary assertions.

Exact replacement 89d1ccadd25668d8c94f460a2ab1ad27a424081a. Matched pytest time went from 31.79 seconds with 34 direct and 4 descendant Git starts to a median of 2.25 seconds and zero Git starts. The three replacement times were 2.24, 2.25, 2.26 seconds. The process observer recorded 8 baseline Python launch attempts and 8, 8, 8 in the three replacement samples. 2 legacy cases exceeded five seconds and zero replacement cases did. The OS execution denial caught legacy Git and all replacement cases passed with Git denied.

Comparable TIA production coverage moved from 784 to 761 of 3,848 lines and from 204 to 194 of 1,178 branches. The evidence retains per-file detail. Process counts combine Trace2 and Python auditing, with inherited trace available to Git descendants. The Python startup probe was not preloaded in arbitrary descendants. UTC sample intervals measure tool wall time. Active engagement duration is unknown.

- [Local evidence](../attachments/2026-12-02-627-tia-historical-local/tia-historical-local-evidence.json)
- [Node timings](../attachments/2026-12-02-627-tia-historical-local/tia-historical-node-timings.csv)
