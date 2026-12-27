REVISE

Subject SHA256 072ced6bce3b40c1221bfe81d7b22918606adb95406bc4c1e4302445a9e2a6c8.

External permit lookup, the synchronous full-row claim, installed `source.digest`, and the 14.1–18.8 hour cap can stand. The exchange rule still blocks the installed Route order.

F1. `Route.check` calls `exchange` for `GET repos/...` and `POST graphql` before `consume` and again after it. `issue_options` can add further calls. The new rule denies an exchange with no armed reference and destroys that reference on every attempt, including failure. Pre-consume check dies with no claim. A post-consume read spends the only mutation reference, so the real write is denied. Treat those installed calls as enumerated reads that leave the reference armed. Consume it only in the one mutation exchange after Route's post-consume validation.

F2. The execution contract still says the pending dispatch is in memory only, while point 2 commits the full row synchronously. Restrict the memory words to the invocation-local reference. Keep the owner-protected SQLite row, shared across invocations, and keep recovery from arming a send.

F3. A permit for the bot matches the exchange actor rule and can write. Admit mutation permits only for the selected primary. Keep the bot on `observe` only.

1458