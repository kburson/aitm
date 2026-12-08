# #469 controlled Claude review qualification

Candidate `971219953bf9dae71453f79c753cb7d655de3141`, tree `a753454255458b42bf083b2363c14c823d2cf967`. The two test-only changes after product candidate `1a98c2b0fa284c835131b412c3cf4e6325d67c6c` leave its capture and reporting code byte-identical.

A fresh owned `Role.REVIEWER` attempt used Claude Code 2.1.331 print with exact `claude-opus-5-5` and a direct arithmetic review prompt. The enrolled launch passed the same-executable, same-working-directory and filtered-environment preflight. The host had no managed Claude settings or MDM enrollment, and the installed CLI classified the individual login as first party. The adapter matched the launch UUID, stream witness and retained request to the enrolled attempt and confirmed terminal `standard / standard / global` usage. It reconciled the native result against the retained request. The capture returned complete usage and the bounded public v2 receipt carries `claude-api-standard-global`. The receipt source digest and pseudonymous bytes are bound in the [publication proof](469-controlled-publication.json). The shipped publisher wrote exact bytes to an isolated file remote. A duplicate call returned the same tip.

| Controlled sample | Uncached input | Cache read | 5-minute write | 1-hour write | Output | Thinking subset | API-equivalent USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Candidate confirmation | 2 | 649 | 0 | 2,583 | 444 | 265 | 0.0296818 |
| Sanitized mixed-report sample | 2 | 649 | 0 | 2,581 | 472 | 291 | 0.0302258 |

The mixed-report fixture is a sanitized projection of the earlier controlled sample. Original source SHA-256 `56e0725c185e007bab3af698a4fed96987ecadfbf556f4074be9a65ef54db6eb`. Replay source SHA-256 `8132a993fd79155b827488cc04f896a2bf663a4d264428a29ab33a3db2e215e7`. Fixture-file SHA-256 `318d3c48ccc2a6542b79c532302416837c05b7e10dd33dbc3cdd8a833d3baa85`. Positive five-minute writes are arithmetic fixtures. The live samples each reported zero five-minute writes. Verified billed spend is unknown.

The qualified surface is the controlled macOS individual-account print route. Other platforms, interactive and child surfaces, unsupported auth routes and receipts without launch proof retain measured usage.

The packaged rate bundle digest is `127abee495ec21ef0b778c9f1d244e96903e0880b084698dbb1637e366d48473`. The reviewed Claude extract digest is `fd5dbf93ab90bf4f05739963658ff89053f63ad7dfd9bcb1baeaa2a34c1e0f12`. [Anthropic November 9 list prices, page 1](https://assets.claude.com/a04aca860a54b7323e33f449706e9b43680e1346.pdf#page=1)

## Report and fixture verification

| Fixture | Report ID | Envelope SHA-256 |
| --- | --- | --- |
| Mixed, original | `21566f19c0b55963ea6e962e279978aa42ee1fe5574d224beb724172c84cbce4` | `94a725a5d719508c153d766e4682339fc6f6a736fd055859bff1e8aa0c281a04` |
| Mixed, repriced | `4e194eeab23d5086b67bfa8b6c09c11c60c7962f3ac6505f1e47450d89eb133d` | `f574a4dc501ee64daec62c972269f7bb4cc82d9112b6145fd732d12a91fee114` |
| Mixed, late observation | `fb9a1057590fdb01a2669f646e7b51cb78c732d766372d836ac18bf96590651a` | `c4329a1d30be02074fb96b023d101d9059254e1778058fd58034c8fff6e8d293` |
| Closed Sol and Opus | `6dbeb883f36b2c1751e4af0b9e118051fae6bef6fd2308dc2aaf468ec424771b` | `d377567984f23b2dd90d30b1d428f9d4ebf13311a82435cc0c1402f2f7f38fcb` |

The original mixed comparison was USD 0.0306068 with Grok provider-reported ticks in a separate field, partial comparison coverage and held story Cost. The closed Sol and Opus control verified complete coverage and the separate Cost verification gate. The original pinned report reopened byte-for-byte after both changes.

The real archived #461 Sol-only envelope reopened in both CLI formats. Rebuilding from its original planning pin and rate card matched envelope SHA-256 `5aa9e19e38a94db902f0ff7f8ffee9b277230c49a7560ffa6a836cfdbed81649`. Exact JSON-view SHA-256 `913a2029161b97a9b475d0f640cd588ecf9fcc4647853362cebd70eed33c8287`. Exact text-view SHA-256 `5c05210b3dad7ea152487e5027e48c331407755f83fc9f6ff4aac99fb614b759`.

The installed Core producer yielded the original and revised bundles for unchanged #459 fixture SHA-256 `eb1da4e1441bdad0d436b9282d5b67e1e6b3dad8e3215e77443de5e211b91c74`. The fixture imported each bundle once and returned duplicate on exact replay. Accepted usage stayed at two rows, pending usage stayed at one, and price-only reconciliation recorded the two priced rows without a second usage charge. A changed same-cutoff usage projection was refused transactionally.
