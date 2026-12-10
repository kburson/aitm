# Gateway spike findings

The real isolated Codex app-server emitted a structured request. The transport inherited #1144's loopback harness. The gate suppressed exposure after an injected pre-commit rollback, suppressed the reply after a failed decision commit, refused a foreign assignment, then completed the native turn only after the matching committed decision was read from a new connection. Replay retained two durable rows. This supports a supervised-client gate. It does not enlist an existing Desktop chat, prove native request retention over a lost machine, or authorize an automatic retry of a transport side effect.

Place [gate_probe.py](gate_probe.py) with the #1144 [native fixture](../../1144/retro/native-probe.py) and its helper modules in a disposable directory. Run python3 -B gate_probe.py. See [sanitized result](result.json).
