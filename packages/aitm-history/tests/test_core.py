def test_installed_v0_contract():
    from unittest.mock import Mock

    from aitm_core.migration.inventory import inventory_v0
    from aitm_core.models.binding import StoryRef
    from aitm_core.models.evidence import OutcomeRecorded
    from aitm_core.models.lifecycle import Estimate, WorkflowObservation

    tip = "a" * 40
    fake = Mock()
    fake.resolve_commit_ref.return_value = tip
    fake.history_with_parents.return_value = [[tip]]
    fake.is_shallow.return_value = False
    fake.commit_tree_oid.return_value = "b" * 40
    path = ".aitm/stories/000/1/events.jsonl"
    fake.read_tree_entries.return_value = f"100644 blob {'c' * 40}\t{path}\0".encode()
    fake.read_blobs.return_value = {
        path: b'{"v":0,"story":1,"type":"example","data":{}}\n'
    }
    inv = inventory_v0(tip, reader=fake)
    assert not inv.blockers and inv.records[0].file_story == StoryRef(story=1).story
    assert (
        Estimate(phase="plan", agent_hours=2, size="S", priority="P1").basis == "effort"
    )
    workflow = WorkflowObservation(
        workflow_id="v0",
        revision="a" * 64,
        state_id="closed",
        label="done",
        terminal=True,
    )
    assert (
        OutcomeRecorded(
            phase="close",
            workflow=workflow,
            disposition="completed",
            actual_agent_hours=None,
            qualification="unknown",
            proof_refs=("fixture",),
        ).actual_agent_hours
        is None
    )
