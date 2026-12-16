import pytest
from test_archive import prepare

from aitm_history import archive, intake
from aitm_history import metrics_eligibility as m

TREE = "d" * 64
VERSION = "e" * 64


def pair(key="a", path=(1,), actor="worker", **changes):
    scope = m.Scope(
        project="project",
        tree=TREE,
        path=path,
        attempt="first",
        cycles=TREE,
        view="inclusive",
    )
    base = dict(
        sample=key, scope=scope, population="synthetic", unit="agent_ms", basis="effort"
    )
    estimate = m.Estimate(**base, value=7200000, recorded=1, origin="original")
    report = m.Report(
        **(
            base
            | dict(
                value=5400000,
                pickup=2,
                closed=3,
                cutoff=4,
                version=VERSION,
                receipt=archive.pin(key),
                lineage="final",
                coverage="complete",
                ordered=True,
                allocation="direct",
                actors=(actor,),
                contributions=(key,),
                window=key,
            )
            | changes
        )
    )
    return estimate, report


def authority(*pairs):
    return m.Population(
        project="project",
        population="synthetic",
        cutoff=4,
        version=VERSION,
        members=tuple(sorted((e.sample, e.digest, r.digest) for e, r in pairs)),
    )


def run(*pairs, pin=None):
    return m.select(
        [e for e, _ in pairs], [r for _, r in pairs], 4, pin or authority(*pairs)
    )


def test_frozen_two_hour_estimate_and_ninety_minute_effort():
    a = pair()
    result = run(a)
    assert result.selected == ("a",)
    assert result.exclusions == ()
    assert result.population == "synthetic"
    changed = pair(receipt="b" * 64)
    assert run(changed, pin=authority(a)).exclusions == (("a", ("unverified-close",)),)
    assert run(changed).digest != result.digest
    assert run(changed).groups == result.groups
    with pytest.raises(ValueError):
        result.selected = ()
    assert run(a) == result


@pytest.mark.parametrize(
    "change,reason",
    [
        (dict(origin="imputed"), "imputed"),
        (dict(origin="historical"), "historical"),
        (dict(recorded=2), "late-estimate"),
        (dict(unit="ms"), "unit"),
        (dict(population="production"), "population"),
        (dict(scope=pair(path=(2,))[0].scope), "scope"),
    ],
)
def test_incompatible_estimate(change, reason):
    e, r = pair()
    assert reason in run((e.model_copy(update=change), r)).exclusions[0][1]


@pytest.mark.parametrize(
    "change,reason",
    [
        (dict(unit="ms"), "unit"),
        (dict(coverage="partial"), "partial"),
        (dict(coverage="disputed"), "disputed"),
        (dict(ordered=False), "chronology"),
        (dict(closed=5), "chronology"),
        (dict(lineage="cancelled", value=0), "cancelled"),
        (dict(lineage="superseded"), "superseded"),
        (dict(allocation="shared"), "shared"),
        (dict(actors=()), "attribution"),
        (dict(contributions=("a", "a")), "attribution"),
        (dict(cutoff=5), "cutoff"),
        (dict(version="a" * 64), "version"),
    ],
)
def test_incompatible_report(change, reason):
    assert reason in run(pair(**change)).exclusions[0][1]


def test_unauthorized_estimate_missing_input_and_duplicate():
    e, r = pair()
    pin = authority((e, r))
    assert (
        "unverified-estimate"
        in run((e.model_copy(update=dict(value=7)), r), pin=pin).exclusions[0][1]
    )
    assert m.select([e], [], 4, pin).exclusions == (("a", ("missing-report",)),)
    assert m.select([], [r], 4, pin).exclusions == (("a", ("missing-estimate",)),)
    with pytest.raises(ValueError):
        m.select([e, e], [r], 4, pin)
    with pytest.raises(ValueError):
        m.select([e], [r], 5, pin)
    with pytest.raises(ValueError):
        run(pair("extra"), pin=pin)


def test_prefer_root_then_disjoint_children_and_group_transitively():
    root = pair("z")
    a = pair("a", (1, 2))
    b = pair("b", (1, 3), "other")
    c = pair("c", (4,), "other")
    d = pair("d", (5,), "unrelated")
    assert run(a, b, root).selected == ("z",)
    result = run(a, b, c, d, pair("z", coverage="partial"))
    assert result.selected == ("a", "b", "c", "d")
    assert result.groups == (("a", "b", "c", "z"), ("d",))
    assert run(d, c, b, a) == run(a, b, c, d)
    assert run(a, pair("b", (1, 2, 3))).exclusions == (("b", ("ancestry",)),)


def test_disallow_reused_claims_and_unproved_shared_windows():
    a = pair()
    assert run(a, pair("b", (2,), "other", contributions=("a",))).exclusions == (
        ("b", ("contribution",)),
    )
    assert not run(a, pair("b", (2,), "other", window="a")).selected
    assert run(
        pair(allocation="verified"),
        pair("b", (2,), "other", window="a", allocation="verified"),
    ).selected == ("a", "b")


def test_replay_only_with_independent_pins(tmp_path, monkeypatch):
    bundle, capture = prepare()
    expected = archive.preview(bundle, capture)["manifest"]
    with pytest.raises(ValueError):
        m.historical(tmp_path, bundle, capture, expected)
    monkeypatch.setattr(intake, "handoff", lambda *_: archive.dependencies())
    archive.publish(tmp_path, bundle, capture, expected, {}, b"", b"")
    result = m.historical(tmp_path, bundle, capture, expected)
    assert result.population == "historical"
    assert result.selected == ()
    assert len(result.exclusions) == 1
    assert "historical" in result.exclusions[0][1]
    with pytest.raises(ValueError):
        m.historical(tmp_path, bundle, "f" * 64, expected)


def test_evaluation_requires_exact_replay_including_rejected_rows():
    a = pair()
    b = pair("b", (2,), coverage="partial")
    result = run(a, b)
    assert result.replay(result.digest) == ("a",)
    with pytest.raises(ValueError):
        run(a, pair("b", (2,), coverage="partial", value=7)).replay(result.digest)
    assert run(a, pair("b", (2,), "other", receipt=a[1].receipt)).selected == ("a",)


def test_waiting_is_also_agent_ms_but_never_effort():
    assert "basis" in run(pair(basis="idle")).exclusions[0][1]


def test_no_direct_estimate_against_inclusive_effort():
    e, r = pair()
    direct = e.scope.model_copy(update={"view": "direct"})
    assert "scope" in run((e.model_copy(update={"scope": direct}), r)).exclusions[0][1]


def test_population_order_does_not_change_selection():
    a, b = pair(), pair("b", (2,))
    pin = authority(a, b)
    assert run(a, b) == run(
        a, b, pin=pin.model_copy(update={"members": pin.members[::-1]})
    )
