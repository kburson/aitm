# Independent source acceptance

- Base `d63b2cd7e9db03e0b7a940de586e2863587433ff`
- Head `3a0f94d6bafe6fe3c177742574e095bfc7cf1dc1`
- Reviewed tree `95f5702ae63933da333a9db3064cc88d2da2cc29`
- Tested merge `40a45dbe8802a8dea428126b3a3879705fa2b449`

Independent review passed 36 focused tests and the exact-base guard.
Separate probes rejected missing lineage, invalid process identity,
unexpected root image, event loss and incomplete drain. Corrections
preserved the inherited #870 guard retirements on the exact target base.

The [exact hosted Darwin gate](https://github.com/kburson/aitm/actions/runs/47256025409)
passed on macOS 26.7.2 arm64 with
Endpoint Security binary SHA-256 `c12c1cf189bdd5ca81e823a230e9627d6715d9fc8464e39626e73385f8b4f7c5`.
It observed four calibration images, two after the pytest root exited,
and five G02 starts with the selected Apple Git developer binary.
Raw machine events stayed in temporary runner storage.

Cross-provider excerpt review passed after correcting workflow
triggers and adding the synthetic suite to the hosted Darwin gate.
The exact merge ref and reviewed tree were bound by the trusted
verifier. Claude review session `aefe3ecd-6478-493d-8d9f-cd70e8f906c3`.

The [signed PR run](https://github.com/kburson/aitm/actions/runs/47256025522/attempts/1) and [Core run](https://github.com/kburson/aitm/actions/runs/47256025469)
passed. Trusted verifier receipt SHA-256 `84799cf6a52788631522ddf66ed7deb229f76b34d826e6c6bb93d93974c6b784`.
The matched C04 suite remains over budget.
