# C42 and C43 exact closeout and restart replay qualification

The two replacements preserve verification of the ordinary merge, atomic closeout and dependent continuation, prior-tip and lost-ack behavior, reconstructed exact replay, and one published completion from a cold writer. All three samples registered zero Git or Python process attempts, with a 0.40-second median. The legacy pair used 3,843 direct and 101 descendant starts in 61.22 seconds. Git-exec denial passed. Fresh comparable Core unit coverage gained 355 lines and 116 branches. [Accepted plan and exact observations](https://github.com/kburson/aitm/blob/15252c227bf24cdedfbcf2599246ef0b8964ab54/.aitm/stories/006/627/retro/2026-12-01-627-replay-local.md)

The exact draft head 14f6878f4066450c8f9c398a974f9686d6a546f7 against a506d168498595d62bb7cc8ca36ad869e87065cd ran as merge b979e92dd3328de569421c277d0fdd577fdce1e8 and tree dca0b11b73d4095bb51b77c0f9160560a59f6e3c. Both hosted workflows and independent exact source review passed. The trusted verifier authenticated that reviewed tree from the exact base. Hosted Core counted 1,443 unit and 67 integration cases, with 4.44% integration. Usage counted 1,644 unit and 142 integration, with 7.95% integration. Both hosted floors and strict caps passed. [Repository CI](https://github.com/kburson/aitm/actions/runs/46810347695) · [Core CI](https://github.com/kburson/aitm/actions/runs/46810347714)

The fresh C16 legacy workflow took 34.54 seconds with 2,089 direct and eight descendant Git starts. The full-suite cap remains open. #627 stays in Dev and #628 stays draft.

- [Hosted readback](../attachments/2026-12-01-627-replay-qualification/replay-hosted.json)
- [Independent exact source review](../attachments/2026-12-01-627-replay-qualification/replay-source-review.json)
- [Trusted verifier](../attachments/2026-12-01-627-replay-qualification/replay-verifier.json)
- [UTC engagement and waits](../attachments/2026-12-01-627-replay-qualification/replay-engagement.json)
