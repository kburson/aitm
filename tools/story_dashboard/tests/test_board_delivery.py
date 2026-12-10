from tools.story_dashboard.board_delivery import build_plan
from tools.story_dashboard.delivery import VERSION


def test_board_plan_replaces_effort_only_from_versioned_delivery():
    snapshot = {
        "repository": "kburson/aitm",
        "planning": {"commit": "1" * 40},
        "stories": [
            {
                "id": 1,
                "state": "done",
                "estimate": {"measure_basis": "effort"},
                "delivery": {
                    "version": VERSION,
                    "actual": {
                        "milliseconds": 7_500_000,
                        "coverage": "complete",
                        "evidence_through_utc": "2026-12-10T12:00:00Z",
                    },
                },
            },
            {
                "id": 2,
                "state": "done",
                "delivery": {
                    "version": VERSION,
                    "actual": {
                        "milliseconds": None,
                        "coverage": "unknown",
                        "evidence_through_utc": None,
                    },
                },
            },
        ],
    }

    def item(number, status="Done"):
        return {
            "id": f"PVTI_{number}",
            "status": status,
            "actual": 0.25,
            "actual coverage": "Partial",
            "content": {
                "type": "Issue",
                "repository": "kburson/aitm",
                "number": number,
            },
        }

    plan = build_plan(snapshot, {"items": [item(1), item(2), item(3)], "totalCount": 3})
    first, second, third = plan["items"]
    assert first["before"] == {"actual": 0.25, "coverage": "Partial"}
    assert first["after"]["actual"] == 2.0833
    assert (
        first["after"]["coverage"]
        == "Delivery v1 · Complete through 2026-12-10T12:00:00Z"
    )
    assert first["estimate_basis"] == "effort"
    assert second["after"] == {"actual": None, "coverage": "Delivery v1 · Unknown"}
    assert third["action"] == "hold"
    assert "after" not in third
