# #468 forwarded Desktop diagnostic and protected replay

**Disposition** One genuine Desktop turn receipt is verified on protected planning. The idle-time publication requirement remains unmet. #468 remains open.

The bounded retained observer recorded its exact starting file offset before the controller sent the single authorized prompt. It was armed 2.806 s before the turn completed. Desktop recorded the launch as `app_tool_send_message`. The started turn was retained at 13:43:00.389 UTC and its exact terminal marker at 13:43:01.899 UTC. The controller sent no follow-up.

The initial observer handled composer user messages. The diagnostic input arrived in a native `codex_app.send_message_to_thread` envelope and was missed. A later composer turn began at 13:43:37.431 UTC. The corrected observer verified the exact tool envelope, originating chat, full prompt and completed answer in retained replay from the original starting offset. The check refused a different source, prompt or tool name. The original live observer did not publish during the idle interval.

The shipped adapter recovered the original enrolled `#468` attempt as a complete Desktop observation. The frozen batch contained exactly one genuine receipt. The existing writer published it in 4.81 s. Authenticated GitHub readback verified the exact bytes as a mode `100644` blob, the only path changed by that commit. Replaying the identical frozen batch took 1.03 s, returned the same commit and left the protected ref unchanged.

- Publication commit `1bda6919ced13cb9f8a6c0b74aee13277a0ac52b`.
- Verified receipt SHA-256 `866355d26a9e92f34279f693b52b9abbc6d6d53c5349f2917222eb6c34689d8b`.
- [Exact protected receipt](https://github.com/kburson/aitm/blob/1bda6919ced13cb9f8a6c0b74aee13277a0ac52b/.aitm/stories/004/468/attachments/effort/session/f0929d7d124777bb7944233aa3fef222cb10a4648895fb4b53cc739fbb2c4e32-r1.json).

This establishes the writer and replay behavior for this forwarded Desktop turn. It does not qualify the observer as a live completion trigger. A fresh approved diagnostic must run the corrected observer before dispatch and measure protected verification before another input in that chat. Ordinary composer, child compatibility and restart qualification remain separate plan gates.
