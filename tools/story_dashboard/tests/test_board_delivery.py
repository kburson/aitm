from dataclasses import dataclass, replace

import pytest

from tools.story_dashboard.board_delivery import (
    ItemIdentity,
    ItemObservation,
    ItemValue,
    apply_item,
    build_plan,
)
from tools.story_dashboard.delivery import DeliveryMeasure

REPO = "kburson/aitm"
DIGEST = "b" * 64
ITEM = ItemIdentity(12, "PVTI_item")


def manifest(delivery, state="done"):
    snapshot = {
        "repository": REPO,
        "planning": {"commit": "a" * 40},
        "stories": [{"id": 12, "state": state, "delivery": delivery.wire()}],
    }
    board = {
        "totalCount": 1,
        "items": [
            {
                "id": ITEM.item_id,
                "status": "Done",
                "actual": 2.0,
                "actual coverage": "Legacy measured effort",
                "content": {"number": 12, "repository": REPO, "type": "Issue"},
            }
        ],
    }
    return build_plan(snapshot, board)["items"][0]


@dataclass
class Writer:
    value: ItemValue
    interrupt: int = 0
    writes: int = 0

    def owns_v1(self, identity):
        return identity == ITEM

    def read(self, identity):
        return ItemObservation(identity, "Done", self.value)

    def set_actual(self, identity, value, *, expected):
        assert self.value == expected
        self.commit(replace(self.value, actual=value))

    def set_coverage(self, identity, value, *, expected):
        assert self.value == expected
        self.commit(replace(self.value, coverage=value))

    def commit(self, value):
        self.value = value
        self.writes += 1
        if self.writes == self.interrupt:
            raise OSError("acknowledgment lost")


def test_completed_legacy_value_has_explicit_blank_target_and_preimage():
    row = manifest(DeliveryMeasure())
    assert row["before"] == {"actual": 2.0, "coverage": "Legacy measured effort"}
    assert row["after"] == {"actual": None, "coverage": "Delivery v1 · Unknown"}
    assert manifest(DeliveryMeasure(), state="dev")["action"] == "hold"


@pytest.mark.parametrize("interrupt", [1, 2, 3])
def test_paired_update_resumes_each_lost_ack_without_repeating_mutation(interrupt):
    row = manifest(DeliveryMeasure())
    writer = Writer(ItemValue(**row["before"]), interrupt)
    with pytest.raises(OSError, match="acknowledgment lost"):
        apply_item(row, manifest_digest=DIGEST, writer=writer)
    apply_item(row, manifest_digest=DIGEST, writer=writer)
    assert writer.value == ItemValue(**row["after"])
    assert writer.writes == 3


def test_rounded_board_hours_and_unknown_live_drift():
    row = manifest(DeliveryMeasure(actual_ms=540, coverage="complete"))
    assert row["after"]["actual"] == 0.0002
    writer = Writer(ItemValue(3, "Unexpected"))
    with pytest.raises(ValueError, match="drifted"):
        apply_item(row, manifest_digest=DIGEST, writer=writer)
    assert writer.writes == 0


def test_rollback_restores_the_archived_pair_after_interruption():
    row = manifest(DeliveryMeasure())
    writer = Writer(ItemValue(**row["after"]), interrupt=2)
    with pytest.raises(OSError, match="acknowledgment lost"):
        apply_item(row, manifest_digest=DIGEST, writer=writer, rollback=True)
    assert writer.value.actual == row["before"]["actual"]
    assert "Pending rollback" in writer.value.coverage
    apply_item(row, manifest_digest=DIGEST, writer=writer, rollback=True)
    assert writer.value == ItemValue(**row["before"])
    assert writer.writes == 3


def test_final_field_drift_reinstates_pending_coverage():
    row = manifest(DeliveryMeasure())

    class RacingWriter(Writer):
        def set_coverage(self, identity, value, *, expected):
            super().set_coverage(identity, value, expected=expected)
            if value == row["after"]["coverage"]:
                self.value = replace(self.value, actual=9)

    writer = RacingWriter(ItemValue(**row["before"]))
    with pytest.raises(ValueError, match="Final Actual and coverage"):
        apply_item(row, manifest_digest=DIGEST, writer=writer)
    assert writer.value.actual == 9
    assert "Pending verification" in writer.value.coverage


@pytest.mark.parametrize("ownership", [None, False])
def test_v2_or_unresolved_ownership_refuses_legacy_projection_and_rollback(ownership):
    class Held(Writer):
        def owns_v1(self, identity):
            return ownership

    row = manifest(DeliveryMeasure())
    for rollback in [False, True]:
        writer = Held(ItemValue(**row["after" if rollback else "before"]))
        with pytest.raises(ValueError, match="ownership"):
            apply_item(row, manifest_digest=DIGEST, writer=writer, rollback=rollback)
        assert writer.writes == 0


def test_github_writer_requires_current_explicit_ownership_before_each_mutation(
    monkeypatch,
):
    from types import SimpleNamespace
    from tools.story_dashboard.project_board import GitHubBoardWriter

    before = ItemValue(1.0, "existing")
    calls = []

    class Transport:
        def _request(self, *args, **kwargs):
            calls.append(args)
            return SimpleNamespace(
                body=b'{"data":{"updateProjectV2ItemFieldValue":{"projectV2Item":{"id":"PVTI_item"}}}}'
            ), None

    def inspect(self, identity):
        return SimpleNamespace(
            observation=ItemObservation(identity, "Done", before),
            actual="actual",
            coverage="coverage",
            project="p",
        )

    monkeypatch.setattr(GitHubBoardWriter, "_inspect", inspect)
    with pytest.raises(ValueError, match="ownership"):
        GitHubBoardWriter(Transport()).set_actual(ITEM, 2, expected=before)
    allowed = {ITEM}
    writer = GitHubBoardWriter(
        Transport(), owns_v1=lambda identity: identity in allowed
    )
    writer.set_actual(ITEM, 2, expected=before)
    allowed.clear()
    with pytest.raises(ValueError, match="ownership"):
        writer.set_coverage(ITEM, "new", expected=before)
    assert len(calls) == 1

    # Losing the grant while the preimage is read must prevent mutation.
    observations = iter((True, False))
    racing = GitHubBoardWriter(Transport(), owns_v1=lambda _: next(observations))
    with pytest.raises(ValueError, match="ownership"):
        racing.set_actual(ITEM, 4, expected=before)
    assert len(calls) == 1


def test_legacy_writer_losing_ownership_during_read_cannot_mutate():
    class Lost(Writer):
        def owns_v1(self, identity):
            return self.enabled

        def read(self, identity):
            self.enabled = False
            return super().read(identity)

    row = manifest(DeliveryMeasure())
    writer = Lost(ItemValue(**row["before"]))
    writer.enabled = True
    with pytest.raises(ValueError, match="ownership"):
        apply_item(row, manifest_digest=DIGEST, writer=writer)
    assert writer.writes == 0
