I'll review the #511 JIT against the C99 contract using only file reads, and report PASS or FAIL with material findings.

**FAIL**

The positive same-target path is specified. A trusted advance of the same literal target with unchanged source and review inputs, including the exact diff digest, may retain the original review. It still requires fresh authenticated CI, links the original review and activation, and invalidates that exact old admission. Equivalence does not grant merge eligibility.

The fresh-XPR rule is not pinned. The C99 contract says source or target changes require a fresh XPR, and the design table says a source-head change, retarget, or failed diff, requirements, inputs, or policy match invalidates XPR applicability. The unit-test task only binds `requires_fresh_xpr` to a missing or mismatched ancestry proof and to a stale or incomplete activation. Source head or tree changes, literal-target or repository changes, and a same-target advance whose diff or review-bound inputs differ are only names in a cover list, with no required status or flag. The integration witness checks CI refresh and old-admission linkage on the positive path only.
