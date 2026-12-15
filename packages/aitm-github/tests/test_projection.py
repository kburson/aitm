from dataclasses import replace
from decimal import Decimal

import pytest
from aitm_core.providers.backlog import ActionKey, IssueRef, PublishedStory
from test_backlog import issue, provider
from test_host import Exchange


def test_rounding_and_gaps():
    from aitm_github.project import Metric

    assert Metric("Actual", "Complete", 180).number() == 0
    assert Metric("Actual", "Partial", 540).number() == 0.0002
    assert Metric("Cost", "Partial", Decimal("2.03")).number() is None
    assert Metric("Cost", "Unknown", None).number() is None
    assert Metric("Cost", "Complete", Decimal("2.03")).number() == 2.03
    for args in [
        ("Cost", "Complete", None),
        ("Actual", "Partial", -1),
        ("Cost", "Complete", 1.0),
        ("Actual", "Complete", True),
    ]:
        with pytest.raises(ValueError):
            Metric(*args).number()


def test_staged_lost_responses_and_manual_divergence():
    from aitm_github.project import Metric, Projection, Projector

    ex = Exchange()
    b = provider(ex)
    pub = PublishedStory(
        issue=IssueRef(issuer=b.issuer, number=1), planning_commit="a" * 40
    )
    action = ActionKey(operation_id="publish", action_id="status")
    plan = Projection(
        pub,
        action,
        "item",
        (),
        status="Done",
        metrics=(
            Metric("Actual", "Partial", 1800000),
            Metric("Cost", "Complete", Decimal("0.03")),
        ),
    )
    current = [plan]
    writes = []
    state = {}

    partial = False

    def handler(method, path, data):
        if path.endswith("issues/1"):
            return issue(1)
        if data["query"].startswith("query"):
            nodes = [dict(field={"id": k}, **v) for k, v in state.items()]
            return {
                "data": {
                    "node": {
                        "project": {"id": "project"},
                        "content": {
                            "id": "N1",
                            "number": 1,
                            "repository": {"databaseId": 42},
                        },
                        "fieldValues": {
                            "nodes": nodes,
                            "pageInfo": {"hasNextPage": partial},
                        },
                    }
                }
            }
        v = data["variables"]
        writes.append(v["field"])
        value = v.get("value", {})
        state[v["field"]] = {
            ("optionId" if k == "singleSelectOptionId" else k): v
            for k, v in value.items()
        }
        raise TimeoutError()

    ex.handler = handler
    b.projector = Projector(lambda: current[0])
    assert b.project_latest(pub, action).status == "completed"
    assert state["Actual-id"] == {"number": 0.5} and state["Status-id"] == {
        "optionId": "done"
    }
    assert writes.index("Actual coverage-id") < writes.index("Actual-id")
    assert writes[-1] == "Owner revision-id"
    count = len(writes)
    assert b.project_latest(pub, action).status == "completed"
    state["Actual-id"] = {"number": 17}
    assert b.project_latest(pub, action).status == "failed"
    current[0] = replace(
        plan, publication=pub.model_copy(update={"planning_commit": "b" * 40})
    )
    assert b.project_latest(pub, action).status == "failed"
    assert len(writes) == count
    current[0] = plan
    partial = True
    assert "partial-item" in b.project_latest(pub, action).evidence
    partial = False
    current[0] = replace(plan, metrics=(Metric("Actual", "Complete", -1),))
    assert b.project_latest(pub, action).status == "failed"
    current[0] = plan
    from aitm_github.host import Failure

    def throttle(*args):
        raise Failure(429, {"retry-after": "23"})

    ex.handler = throttle
    assert "23" in b.project_latest(pub, action).evidence
    ex.handler = lambda *args: (
        issue(1) if args[1].endswith("issues/1") else {"data": {"node": {}}}
    )
    assert b.project_latest(pub, action).status == "failed"
    ex.project["fields"]["nodes"][0]["options"] *= 2
    assert "unknown-status" in b.project_latest(pub, action).evidence
