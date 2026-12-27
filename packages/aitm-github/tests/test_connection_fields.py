"""Only the two approved absent projections of a published refinement."""

from dataclasses import replace

import pytest
from aitm_core.providers.housekeeping import Hold
from test_configured import Project, destination

from aitm_github.configured import Route
from aitm_github.configured_board import Board
from aitm_github.connection_entry import refine


class Fixture(Project):
    fresh = True
    receipt = True

    def get(self, r):
        if r[0] == "refinement":
            return self.fresh and r[5] == "published"
        if r[0] == "receipt" and not self.receipt:
            return False
        return super().get(r)


def item(story):
    op = Fixture(destination())
    original = op.get

    def read(request):
        data = original(request)
        if request[0] == "graphql":
            data["data"]["repository"]["issue"]["number"] = story
        return data

    op.get = read
    board = Board(Route(op.d, op, "create", "bot"), story, "I")
    board.join()
    board.transition("item", None, "d")
    op.writes.clear()
    return board, dict(
        mode="initialize",
        field="size",
        value="S",
        item="item",
        status="d",
        basis="hours",
        publication="published",
        W=True,
    )


def test_four_effects_and_fifth_refused():
    total = 0
    for story in (101, 102):
        board, a = item(story)
        op = board.route.operator
        assert refine(board, a) == "verified"
        b = a | dict(field="estimate", value=2.5)
        assert refine(board, b) == "verified"
        assert refine(board, b | dict(mode="audit-field")) == "verified"
        assert refine(board, a) == "verified"
        # Same subject, new grant and missing value still cannot be initialized twice.
        op.items[0]["fieldValues"]["nodes"] = [op.values[0]]
        op.items[0]["fieldValues"]["totalCount"] = 1
        with pytest.raises(Hold):
            refine(replace(board, route=replace(board.route, operation="another")), a)
        total += len(op.writes)
    assert total == 4


@pytest.mark.parametrize(
    "case",
    [
        "stale",
        "race",
        "no-W",
        "partial",
        "no-exclusion",
        "foreign",
        "bad-value",
        "audit",
    ],
)
def test_no_ambiguous_send(case):
    board, a = item(101)
    op = board.route.operator
    if case == "stale":
        op.fresh = False
    if case == "no-W":
        a["W"] = False
    if case == "foreign":
        a["item"] = "foreign"
    if case == "no-exclusion":
        op.exclusive = lambda e: False
    if case == "bad-value":
        a.update(field="estimate", value=True)
    if case == "partial":
        op.items[0]["fieldValues"]["pageInfo"]["hasNextPage"] = True
    if case == "race":

        def consume(key, fp):
            op.fresh = False
            return True

        op.consume = consume
    if case == "audit":
        a["mode"] = "audit-field"
    with pytest.raises(Hold):
        refine(board, a)
    assert not op.writes


def test_claimed_equal_without_receipt_and_unclaimed_equal():
    board, a = item(101)
    op = board.route.operator
    assert refine(board, a) == "verified"
    op.receipt = False
    with pytest.raises(Hold):
        refine(board, a)
    op.claims.clear()
    assert refine(board, a) == "unchanged"
    b = a | dict(field="estimate", value=1)
    op.receipt = True
    assert refine(board, b) == "verified"
    with pytest.raises(Hold):
        refine(board, b | dict(value=2))
    assert len(op.writes) == 2


def test_lost_reply_reconciled_once():
    board, a = item(101)
    op = board.route.operator
    original = op.exchange

    def lose(actor, m, path, body):
        result = original(actor, m, path, body)
        if op.writes:
            raise TimeoutError
        return result

    op.exchange = lose
    with pytest.raises(TimeoutError):
        refine(board, a)
    op.exchange = original
    assert refine(board, a) == "verified"
    assert len(op.writes) == 1
