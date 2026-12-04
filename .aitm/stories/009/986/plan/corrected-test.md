# #986 exact verifier receipt correction

The first candidate `4858dc6c820f49a1f14ac38da3a1c30e09575c6d`,
tree `cc380ecd984ee18b74b468eb5ca7cf15f6390d48`, passed independent
review. Cross-provider review failed its new receipt byte assertion:
the test assumed LF on every host. The prior and selected writers
both open the receipt as UTF-8 text with native line translation.
A Python text stream with explicit CRLF reproduced the assertion
difference without opening a Windows runner.

Candidate `d98411cc06652e76ad74367c3e4e4581f054d8fb`,
tree `7bd542534c27275e23b04ec1fffb7c3fe3884de7`,
corrects the assertion to use the host line ending. It preserves the
production receipt format on Linux and the native behavior of other
hosts. All 124 focused tests passed locally. The corrected candidate
requires fresh independent and cross-provider reviews, authenticated
candidate CI and trusted-base verification.
