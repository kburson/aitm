# #1244 · Independent source review

- [bdd96b41f](grok-bdd96b41f.md)
- [c08704705](grok-c08704705.md)
- [adc952b28](grok-adc952b28.md)
- [0c4f35fe7](grok-0c4f35fe7.md)

The first two reviews requested changes. Usage content hashes now bracket the build. One trial stopped on a concurrent change and a fresh run passed. Scratch restoration uses a copy of the previous launcher and checks its digest. The tests inject installation failure and interruption before and after atomic replacement. Each switch has separate staging. The registry must support version 1 for entry and exit, while the unmodified default workflow uses Done entry only. Registering the same check twice on one edge would violate the workflow contract. The reviewer accepted these changes on adc952b28.

CI caught unregistered external call sites, an inline Markdown placeholder and five missing inventory entries. Recorded each runner call with its reason, corrected the Markdown and counted all five filesystem tests as local integration on both hosts. Reviewed again on the exact final tree.
