# Independent draft gate-control review for #628

Grok 4.7 reviewed the complete exact candidate in one read-only call with zero tool calls. The submitted bytes and complete response match the transcript.

PASS
base a506d168498595d62bb7cc8ca36ad869e87065cd
head 960fd3bb7e94db31aa9b34031e31a678f96f00b7
synthetic 2c81f0ea4a583266518dbc4ef49934b1a2fe1f2a
ordered parents a506d168498595d62bb7cc8ca36ad869e87065cd, 960fd3bb7e94db31aa9b34031e31a678f96f00b7
tree fadd80417cbbfab0722c941ac96e85173f131022

No material gate or contract blocker. Final hosted Core run 46454787453 and repository run 46454787435 match that merge and tree, with both parents in that order, and every recorded job succeeded. Core collection stays 1323 unit and 114 integration (1437). That still meets the 92% unit floor and the strict sub-8% integration cap. Usage 1644/142/1786 still meets the 92% floor. Reconcile still requires the planned lanes to equal an independent collection.

External Git proofs that this diff does not replace remain in place: C05 ref and object checks, C09 publication, C64 lease/push, and C74 installed idea authoring. C19 still seeds one draft plus attachment, discards and retries from a fresh clone, and checks the pre-discard parent, prior draft tree on the bare remote, attachment removal, tombstone content, and the same retry operation ID. The collision case still keeps the unsuffixed and `-2` tombstones, distinct left/right identities, the recovery ref, and a new operation ID. Both remote-advance cases still check the disjoint parent and the attachment case whose remote tip does not move. Lost CAS still keeps the request, omits the receipt, publishes a new operation ID, and leaves the competing history.

Unit seams cover argv, stdin, capture, Git-variable isolation, selected index, `GIT_TRACE2_EVENT` passthrough, `GitCommandError`, update-ref stale versus hard failure, ancestry refusal, and the literal lease. Duration weights come from calibration commit `9924463bc0572085a87b076f7391f0a7d899f587` and tree `b4d5c44864c12e345d3399f4f7ec2db97ebd0180`, not from this merge. The 114 weight keys are integration IDs only; packing iterates the live collection, so a stale ID cannot enter a lane. C01 stays one setup group. One unit lane remains.

Reviewer engagement: Unknown.

REVIEW COMPLETE
