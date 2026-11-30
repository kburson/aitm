<!-- ai-peer-review-template version="1" digest="sha256:e53bf4d9991ae94a699fede1d62fd90324e45923de951babcb8d9ad237900bd9" -->

# Review manifest

Mode: `normal`

```json
{
  "acceptance_basis": "reviewer-consensus",
  "artifact_history": [
    {
      "blob": "6c83c0a9ce6645e525dd9c4e79c731188fef946c",
      "commit": "02843fb5108ce6b0a0d98c7f82e4a0c0a43194b1",
      "digest": "sha256:b0dbf675d6995ede213bcb87d8dba639bcbff4bb8c19088302c08df453f0aef4",
      "path": ".aitm/stories/006/614/plan/2026-11-29-614-core-test-suite-optimization.md",
      "snapshot": null,
      "turn": 0
    },
    {
      "blob": "39b2697697809d634974f368a83432f66dca4251",
      "commit": "ea0a1a171282512c837ae89ecc1e2487e24b02f4",
      "digest": "sha256:5b441af5e3652332848c2927b9223fd08cf49d6fa7292f780c9173a9bd0d04c3",
      "path": ".aitm/stories/006/614/plan/2026-11-29-614-core-test-suite-optimization.md",
      "snapshot": null,
      "turn": 1
    }
  ],
  "artifact_path": ".aitm/stories/006/614/plan/2026-11-29-614-core-test-suite-optimization.md",
  "authority": {
    "acceptance_attestation": null,
    "policy": "unavailable",
    "verifier": null
  },
  "authority_assurance": "unavailable",
  "claims": [
    {
      "claim_id": "claim-add38e8f-401d-4c8d-a805-b7d62e49230e",
      "claimed_at": "2026-11-30T02:16:03.532Z",
      "expires_at": "2026-11-30T10:16:03.532Z",
      "host": "claude-code",
      "last_activity_at": "2026-11-30T02:16:03.532Z",
      "role": "reviewer",
      "session_fingerprint": "sha256:9d4e3f5fdc24a804dfa787209a08d73bfdb6ebb96ff4a1673fbe550112e80a42"
    },
    {
      "claim_id": "claim-19e9cffd-2d4b-436d-837c-f071762bb024",
      "claimed_at": "2026-11-30T02:17:41.612Z",
      "expires_at": "2026-11-30T10:17:41.612Z",
      "host": "codex",
      "last_activity_at": "2026-11-30T02:17:41.612Z",
      "role": "author",
      "session_fingerprint": "sha256:115a63795fc355eb6cf13297e5282665074f05c76a6fc6f5ff1578e07c605f6d"
    }
  ],
  "commit_mode": "normal",
  "final_commit": "ea0a1a171282512c837ae89ecc1e2487e24b02f4",
  "human_decision": null,
  "identity_changes": [
    {
      "identity": {
        "evidence": {
          "model": {
            "assurance": "declared",
            "conflict": false,
            "declared_id": null,
            "observed_id": null,
            "requested_id": "gpt-6.2-sol",
            "source": "launch-request"
          },
          "session": {
            "assurance": "declared",
            "fingerprint": "sha256:115a63795fc355eb6cf13297e5282665074f05c76a6fc6f5ff1578e07c605f6d",
            "source": "official-runtime"
          }
        },
        "host": "codex",
        "identity_source": "runtime",
        "joined_at": "2026-11-30T02:15:23.717Z",
        "model_display": "gpt-6.2-sol",
        "model_id": "gpt-6.2-sol",
        "provider": "openai",
        "role": "author",
        "session_fingerprint": "sha256:115a63795fc355eb6cf13297e5282665074f05c76a6fc6f5ff1578e07c605f6d"
      },
      "role": "author",
      "sequence": 3
    }
  ],
  "lineage_receipt": {
    "attempts": [
      {
        "consumed_grant_digest": null,
        "event_log_digest": "sha256:53e4ac94f119b2d96c5d624e17c1b2f18441b7cb752f650fdbf520c68a4f44d6",
        "predecessor_review_id": null,
        "reciprocal_receipt_digest": null,
        "record_id": "review-204160889ae46896201fb769e999fc01",
        "recovery_claim_digest": null,
        "recovery_id": null,
        "recovery_ordinal": 0,
        "review_id": "review-204160889ae46896201fb769e999fc01",
        "root_review_id": "review-204160889ae46896201fb769e999fc01",
        "successor_review_id": null
      }
    ],
    "complete": true,
    "schema": "ai-peer-review.lineage-receipt/v1"
  },
  "participants": {
    "author": {
      "evidence": {
        "model": {
          "assurance": "declared",
          "conflict": false,
          "declared_id": null,
          "observed_id": null,
          "requested_id": "gpt-6.2-sol",
          "source": "launch-request"
        },
        "session": {
          "assurance": "declared",
          "fingerprint": "sha256:115a63795fc355eb6cf13297e5282665074f05c76a6fc6f5ff1578e07c605f6d",
          "source": "official-runtime"
        }
      },
      "host": "codex",
      "identity_source": "runtime",
      "joined_at": "2026-11-30T02:15:23.717Z",
      "model_display": "gpt-6.2-sol",
      "model_id": "gpt-6.2-sol",
      "provider": "openai",
      "role": "author",
      "session_fingerprint": "sha256:115a63795fc355eb6cf13297e5282665074f05c76a6fc6f5ff1578e07c605f6d"
    },
    "reviewer": {
      "evidence": {
        "model": {
          "assurance": "declared",
          "conflict": false,
          "declared_id": "claude-opus-5-5",
          "observed_id": null,
          "requested_id": null,
          "source": "environment-declaration"
        },
        "session": {
          "assurance": "declared",
          "fingerprint": "sha256:9d4e3f5fdc24a804dfa787209a08d73bfdb6ebb96ff4a1673fbe550112e80a42",
          "source": "environment-declaration"
        }
      },
      "host": "claude-code",
      "identity_source": "runtime",
      "joined_at": "2026-11-30T02:16:03.498Z",
      "model_display": "claude-opus-5-5",
      "model_id": "claude-opus-5-5",
      "provider": "anthropic",
      "role": "reviewer",
      "session_fingerprint": "sha256:9d4e3f5fdc24a804dfa787209a08d73bfdb6ebb96ff4a1673fbe550112e80a42"
    }
  },
  "record_id": "review-204160889ae46896201fb769e999fc01",
  "recoveries": [],
  "residual_risk": [
    "human-authority-unavailable"
  ],
  "review_id": "review-204160889ae46896201fb769e999fc01",
  "runtime": {
    "adapter_version": "1.0.0",
    "author": {
      "effort": "medium",
      "host": "codex",
      "model_display": "gpt-6.2-sol",
      "model_id": "gpt-6.2-sol",
      "provider": "openai"
    },
    "classification": "XPR",
    "ownership": "broker",
    "project_root_digest": "1f27db5e7d348481f6b667746da9c793d3586de43f379a59d75faf009a91ea45",
    "reviewer": {
      "effort": "medium",
      "host": "claude-code",
      "model_display": "claude-opus-5-5",
      "model_id": "claude-opus-5-5",
      "provider": "anthropic",
      "selector": "claude"
    },
    "schema": "ai-peer-review.runtime/v1",
    "transport_mode": "manual"
  },
  "schema": "ai-peer-review.manifest/v1",
  "startup_commit": "02843fb5108ce6b0a0d98c7f82e4a0c0a43194b1",
  "status": "accepted",
  "supplements": [],
  "turns": [
    {
      "artifact": {
        "blob": "39b2697697809d634974f368a83432f66dca4251",
        "digest": "sha256:5b441af5e3652332848c2927b9223fd08cf49d6fa7292f780c9173a9bd0d04c3",
        "path": ".aitm/stories/006/614/plan/2026-11-29-614-core-test-suite-optimization.md"
      },
      "author_response": {
        "digest": "sha256:110d1c6bc78e787c8c28413929ba76e9f4fd816aca0b12bbb8eaf0a24abddebc",
        "path": "docs/peer-reviews-614-authenticated-recovery/plan/2026-11-30-2026-11-29-614-core-test-suite-optimization-review-204160889ae46896201fb769e999fc01/review-204160889ae46896201fb769e999fc01-author-response-1.md"
      },
      "commit": "ea0a1a171282512c837ae89ecc1e2487e24b02f4",
      "decision": "revisions-requested",
      "finding_ids": [
        "R1-F001",
        "R1-F002",
        "R1-F003"
      ],
      "reviewer_response": {
        "digest": "sha256:85bc43848bf1efe72e881a175988d0b507538eb378dc80f186081d1c961e633a",
        "path": "docs/peer-reviews-614-authenticated-recovery/plan/2026-11-30-2026-11-29-614-core-test-suite-optimization-review-204160889ae46896201fb769e999fc01/review-204160889ae46896201fb769e999fc01-reviewer-response-1.md"
      },
      "snapshot": null,
      "turn": 1
    },
    {
      "artifact": null,
      "author_response": null,
      "commit": null,
      "decision": "accepted",
      "finding_ids": [],
      "reviewer_response": {
        "digest": "sha256:b2571b50082c9c311c066af3d936bb485b1c06b061eefb8b005c5f2f0be31c01",
        "path": "docs/peer-reviews-614-authenticated-recovery/plan/2026-11-30-2026-11-29-614-core-test-suite-optimization-review-204160889ae46896201fb769e999fc01/review-204160889ae46896201fb769e999fc01-reviewer-response-2.md"
      },
      "snapshot": null,
      "turn": 2
    }
  ]
}
```
