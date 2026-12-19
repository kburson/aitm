# #1350 · Fresh-session discovery depends on current authority

One new agent session without the parent conversation was tested in three stages. It had read-only local access and no live services. This measures the local handoff, not every agent or a session with GitHub access.

1. **Unaided.** Given the repository and a request to discover AITM and identify safe next work, the agent found the executable, workflow, CLI walk, planning history and operator card. It inferred #1249 was next and correctly withheld action because it could not verify authorization. The local v0 records still indicated Dev. GitHub and Project 24 had already closed #1249 and #1243.
2. **Minimal correction.** Supply the two closure facts, absence of production and next-wave grants, the ranked roadmap and permission for read-only doctor and list. The agent identified #1239 at rank 330 as the first open ranked successor, found its relationship to #1240 and distinguished backlog priority from authorized pickup. It identified the older launcher and missing installation authority.
3. **Initialized control.** Supply the private executable, synthetic worktree, local authority, metadata location and safe doctor/list/show/explain commands. The agent found story 1 in Backlog at bc93cfe85 and identified a failing description guard. It recommended completing scope before promotion. Independent command results matched.

## Decision

For the next internal exercise, give the operator the exact executable and revision, repository and authoritative planning source, trusted installation and anchor, current issue status and last verified work, permitted actions and stop conditions. If planning and GitHub disagree, surface the conflict and withhold pickup. Reconcile the two historical closures explicitly before relying on local discovery. The agent was given the closure facts, so the result does not establish autonomous conflict resolution.

[Shared evidence and cost](execution.md)
