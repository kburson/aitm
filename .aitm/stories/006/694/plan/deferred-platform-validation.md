# Deferred macOS and Windows validation

Linux signed candidate CI, review, trusted verification and exact landed
trunk CI govern ordinary PR and story acceptance. macOS and Windows checks
execute through the isolated sweep. Its queue, runner assignment, and job
completion are outside the ordinary PR and story gate. Once an upstream
story meets its acceptance criteria and records any required deferred
request, it can move to Done and release its dependants.

## Receipt at story closure

Record one durable request for each affected platform or a shared batch.
Keep the request with the story evidence, and link it from the delivery
PR and the story. The receipt records the story, PR, exact landed trunk
SHA, affected platform and check selectors, intended sweep slot or queue
key, request registration time in UTC, and who owns triage. Set the state
to `scheduled — deferred`. Add the Actions run and attempt link when
GitHub registers the run. If a newer trunk snapshot is selected for a
batch, record its tested SHA and prove the requested landed SHA is an
ancestor in the covered range. Keep the original request and append the
verified outcome, platform and run link when available. A request is
evidence of scheduling. A pass requires authentic execution evidence.

Use a durable request identifier before Actions creates a run, so runner
assignment or a delayed schedule cannot hold story closure. A missing
or delayed sweep is actionable queue health. Retry or reconcile it
within the same isolated lane, without opening parallel native jobs.
Review stale requests, runner availability and failures early. Changes
that repair the sweep or its assertions can continue during a hold.

## Sweep failure and recovery

An authenticated native test failure establishes a delivery hold on
ordinary story starts and acceptance until the failing checks are
cleared. Pending, canceled, or infrastructure-only attempts leave the
last confirmed decision in place. Publish the failing IDs, exact tested
SHA, run attempt, repair owner and linked affected stories. Reopen a
closed story only when the failure is attributable to its delivery.
Clear the hold with a verified passing run of the affected native
checks on trunk containing the repair. Record the clearing evidence
against the original failure. Keep the existing category advisory
[#418](https://github.com/kburson/aitm/issues/418) as its own signal.

## Rollout boundary

First establish and verify the isolated batch and deferred receipts,
then remove reactive native triggers and decouple category
reconciliation from native runner availability. Use the existing
[platform inventory](platform-ci-inventory.md) for test selectors and
reduce duplicate coverage only after tracing the successor assertions.
Verify receipt handling, test-failure classification, hold behavior
and recovery on Linux with fixtures. Consume the next approved isolated
native sweep for live verification.

[Git process-budget evidence](hosted-darwin-matched-matrix.md) remains
an observed failure of the measured roster. The deferred receipt policy
applies to routine delivery. Required exact qualification claims,
including the C04 process limits and the C06 support matrix, use their
own evidenced acceptance. Track unavailable or deferred qualification
explicitly.

[Toolkit story #879](https://github.com/kburson/aitm/issues/879) tracks
implementation of deferred receipts, story admission, and recovery.
