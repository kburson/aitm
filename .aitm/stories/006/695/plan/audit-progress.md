# Integration and adapter audit progress

Guard comparison from the original native guard rollout `dab04e8f3f24d58820fab97978d2baff9c2f7edc` to delivered trunk `1c8e890cb3aab8d66a649581821dfa0b0f575f63`.

| Guard family | Starting legacy entries | Remaining legacy entries | Net retired |
| --- | ---: | ---: | ---: |
| git | 169 | 114 | 55 |
| gh | 16 | 2 | 14 |
| http | 2 | 2 | 0 |
| filesystem | 453 | 306 | 147 |
| sqlite | 9 | 6 | 3 |
| process | 48 | 25 | 23 |
| Total | 697 | 455 | 242 |

These are exact static guard fingerprints. Each remaining entry still requires source ownership or a real typed adapter. The count includes repeated invocations and conservative matches, so it cannot measure executed calls or test coverage.

The archived test-by-test inventory and its dispositions remain in [the trunk external-interface inventory](https://github.com/kburson/aitm/tree/trunk/docs/architecture/external-interfaces). The current signed Linux Core collection for the dashboard Git refresh observed 1,818 unit and 28 integration tests, with a 1.52% integration share. Usage observed 2,171 unit and 135 integration tests in the same PR's main CI. [Core run](https://github.com/kburson/aitm/actions/runs/47056731259) · [Usage run](https://github.com/kburson/aitm/actions/runs/47056730986)

Final C05 still requires all dependency stories, exact matched coverage/timing and outcomes, and empty legacy entries. The current duration inventory retains its older timing source until the final native topology is stable.
