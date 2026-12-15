# M2 legacy source qualification

[PR #1177](https://github.com/kburson/aitm/pull/1177) delivers the private aitm-github 0.1.0 wheel against #72 Core 0.1.0. Installed tests passed locally and in [hosted CI](https://github.com/kburson/aitm/actions/runs/49459435920). Both builds produced SHA-256 a91c289966ef557ccb4cf51e55efdd5f5cee58e3b942c7864286274cc188559c.

The user approved up to ten public issues with at most 100 comments each and literal Timing Log selection. The anonymous read used only issue 2171 with a 2026-12-15 03:50 UTC inclusive creation cutoff. Acquisition followed the cutoff. The review's reference to pre-cutoff acquisition means pre-cutoff records. Two comments evaluated, one selected. No raw bodies retained. The receipt covers current bytes, with no claim about historical edits. M7 will need its own capture to replay records.

Verify live.json against RFC 8785 SHA-256 4186a00eeb227793de26fe9ec5af70ea3727d61b10aa514e19980a245e633a53, independently pinned source a7d9041914111f41318892b05c3bace4f34d88f1, tree 58e0e973227da091264e0688548ef3d0239ba0fa and wheel above. Both the original and successor wheel accepted this handoff. Use expected_version="0.1.0" with the successor.

The first independent SAR returned findings. The revised candidate passed SAR with 21 installed tests. The trusted base verifier passed [PR CI](https://github.com/kburson/aitm/actions/runs/49459435922) on the reviewed tree. See final-verifier.json for the tested merge and authenticated artifact. No release or hosting configuration changed.
