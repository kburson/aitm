# #1141 scoped fault and recovery witnesses

Four disposable Codex app-server threads ran against a local scripted model endpoint. The managed recorder and independent native session transcript were separate. Each trial used its own project and cycle. The records identify the exact thread and native tool call locally. This export retains the scope, hashes and timestamps.

| Fault | Hold | Recovery |
| --- | --- | --- |
| Middle event omitted from the exported stream | Independent producer checkpoint rejected the truncated export | Cold read returned the original sealed bytes and checkpoint |
| Recorder terminal event withheld | The producer could supply no terminal checkpoint despite an already completed native turn | A separate process read the exact native completion and appended the corresponding Done once |
| Unblock acknowledgment withheld after Codex acted | The open request prevented terminal checkpoint qualification | A separate process matched the durable native tool output to the original intent digest and retained the native effect time |
| Capture controller restarted while the effect was outstanding | The restarted process found the exact pending request and waited without recording an effect | It independently read the one response when it appeared and replayed without forwarding the decision again |

All four trials independently verified their final producer checkpoint. Subsequent replay returned the same checkpoint and sealed bytes. For the two unblock cases, the capture append was later than the recovered endpoint time. The latter is the appropriate end of the waiting interval.

These are native fault witnesses within a disposable harness. The live board cutover still requires a registered production endpoint reader, a signed aggregate witness with independently enrolled child closes, and approval of the exact delivery candidate. The board preimage remains read-only.
