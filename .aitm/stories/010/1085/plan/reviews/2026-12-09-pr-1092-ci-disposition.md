# Return to development after hosted file policy

Exact candidate `fb8b614367a16db872d75df3e2a8ce7402adb159` passed Core CI and both installed archive and closeout cases. General CI's required file-checks step rejected the new direct Git call in `delivery/record.py:_archive_ref` with call site fingerprint `d5493566c8a0`. The evidence collector withheld candidate admission because that required dependency failed. [Initial general CI](https://github.com/kburson/aitm/actions/runs/48245473480)

Keep PR #1092 as a draft and use the existing read-only Git adapter boundary. The archive observer still requires an exact literal ref observation that binds directness and object ID together. Preserve the tested same-OID symbolic-ref denial and all existing remote adapter behavior. The replacement requires local external-call scanning, exact native and unit verification, and fresh hosted and independent acceptance.
