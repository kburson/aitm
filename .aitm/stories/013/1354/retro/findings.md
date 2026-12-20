# #1354 · Trusted execution receipts for #1239

**Conditional success for substitution detection. Independent execution trust remains unproved.** The disposable runner actually ran the #1353 read-only identity check. It never ran #1239 implementation or acceptance work. The receipt records this check only.

## Experiment

Use the interpreter from the private installation, isolated mode and a fresh cycle. Keep a challenge, pinned public key digest and expected spec outside the working directory. Pin the interpreter and script bytes, arguments, working directory, environment, input files, project and story manifest digest, cycle and expected output. Compare the files before and after launching the process. Record start, end, exit and stdout and stderr digests. Sign with a disposable Ed25519 key via OpenSSL. Verify against the retained expectation and record challenge consumption in a separate SQLite transaction. Repeated verification reads the same receipt without issuing another credit. The final verifier uses one payload snapshot for signature verification, parsing and replay identity.

| Test | Result |
| --- | --- |
| Actual resolver, then verification from a new process | Accepted once, exact retry returned replay |
| Substitute /usr/bin/true, echo printing the exact expected line, and /usr/bin/false | All three signed executions refused on command mismatch |
| Signed variants with changed output, error, challenge, exit, time order, pin, cycle, interpreter, script, environment, directory, story or file inputs | All 13 refused |
| Foreign signer, edited receipt, conflicting second receipt and unavailable public key | Four refusals, including one missing-file error |
| Changed manifest, resolver or issue file | All three refused before execution |
| Same signer makes a claim without a new run | Accepted in an empty test ledger |
| Reuse original proof after losing consumption history | Accepted in another empty ledger |

The twenty verifier refusals and three preflight stops repeated after the verifier snapshot change. The two successful counterexamples used separate test ledgers. The original ledger continued to deduplicate.

## Decision

Require a runner that owns its command policy, key and durable challenge history independently of the work being tested before relying on a receipt for delivery. One local account controlled all of these in the experiment. Process dependencies and transient file changes were not fully isolated. A signature authenticates the signer's statement. A dishonest signer can still make an unearned claim. Use this evidence only to support investigation.

## Combined #1354 and #1355 control

Private installation at f4c112179b6a5473460eebf70ea1cb101ddcd45f, planning base 05b34476dfb33386f163527c65ef6f2820a40526. Retained #1353's exact historical parent draft allowance and documented issue prose rank exception (140.6 versus planning and board 330). Strict text matching still failed. These exceptions are specific to this fixture.

With a fresh test ledger the consumer held a simulated closed issue before creating any entry. A pair of live reads allowed the original receipt once. A simulated closure held the retry. The next live pair returned replay without new credit. All credit was synthetic and private. This sequence leaves a window between reads and consumption. No product, pilot, subject, or delivery changes.

## Independent review and Agent Cost

One Grok 4.7 review of both experiment summaries returned PASS separately on the advisory inferences. No implementation approval. The combined control was verified locally in addition to the reviewed cases. Shared receipt 441d754d46ae4098bfa2bb87bd9dfea83d3b3308b1fcb99190895df9055f8cb7. Private spikes-1354-55 evidence manifest 1fed1637088bd75e1febfc32fd2eb215367a00527a41c39e8148d61173dd8e78. Shared review cost counted once on #1354. Partial session coverage within the research timebox. Actual unknown. Linked PR inapplicable for planning-only work.

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 shared review | 1,536 | 18,707 | 1,133 | 0.0152932 | Unknown |
