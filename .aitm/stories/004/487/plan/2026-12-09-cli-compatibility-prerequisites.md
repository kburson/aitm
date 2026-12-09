# EP18 installed CLI compatibility prerequisites

The owner authorized two separately reviewed parser repairs before the #66 audit. The exact installed #1102 recovery candidate rejected `promote --to`, `demote --to` and `duplicate --of` before the native handler checked repository authority. The incumbent spellings reached the existing handler. The reviewed Core CLI map requires the documented options. [Accepted Core CLI map](https://github.com/kburson/aitm/blob/bd4adf06c90fcf02bf0930bbdec5d477aa951740/.aitm/stories/000/2/plan/core-implementation-plan.md#cli-coverage-map)

| Prerequisite | Owning Core contract | Scope |
| --- | --- | --- |
| [#1114](https://github.com/kburson/aitm/issues/1114) | #37 | Restore installed promote and demote --to as a compatibility spelling for --target, with identical state, holder, reason and authorization semantics. |
| [#1113](https://github.com/kburson/aitm/issues/1113) | #38 | Restore installed duplicate --of as a compatibility spelling for --replacement, with identical replacement, reason, holder and cycle checks. Preserve supersede’s existing option contract. |

The two producers retain the current flags and existing lifecycle and disposition behavior. Each producer has its own independent Plan and source review. #66 owns the installed audit and final aggregate.

The exact integration order is #51 → #1082 → #1083 → #1084 → #1085 → #52 → #1089 → #1090 → #1091 → #1097 → #1098 → #1099 → #1100 → #1101 → #57 → #65 → #1102 → #1103 → #1104 → #67 → #1114 → #1113 → #66. [Prior recovery scope](2026-12-09-recovery-prerequisites.md)
