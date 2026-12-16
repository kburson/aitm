"""Approved fictional records. No access to local files or real project metadata."""

COMMIT = "ac12" * 10
TREE = "ef34" * 10
SUMMARIES = {
    "design": "Each coastal station buffers hourly readings while offline.",
    "plan": "Pilot two stations before adding the estuary network.",
    "bump": "One buoy reported local time after a battery swap.",
    "lesson": "Check the clock against UTC at each reconnect.",
    "retrospective": "Replay caught the duplicate tide reading before publication.",
    "confidence": "Moderate. The offshore station still needs a storm trial.",
}
DOCUMENTS = {
    "design": (
        "A station samples tide height once an hour. It records the UTC hour, "
        "station code and height in centimeters before attempting transmission. "
        "The station retains each sample until the archive acknowledges it. "
        "The archive uses station and hour as a unique key. A repeated sample "
        "with a different height goes to the field team for review."
    ),
    "plan": (
        "Install one station at the pier and one at the inlet. Collect 24 hourly "
        "samples at each station. Disconnect the inlet for three hours and restore "
        "its link. Confirm that the archive contains 48 distinct readings and "
        "matches both station logs. If any sample differs, pause the rollout and "
        "repeat the pilot after recalibration."
    ),
}
ROWS = (
    (101, "Coastal observations", None, "backlog dev"),
    (102, "Synchronize tide readings", 101, "backlog dev review dev review done"),
    (103, "Calibrate sensors", 101, "backlog dev"),
    (104, "Annotate field notes", 101, "backlog dev review"),
    (105, "Review station placement", 101, "backlog"),
    (106, "Estuary pilot", None, "backlog"),
    (107, "Map channel depths", 106, "backlog dev review done"),
    (108, "Compare salinity samples", 106, "backlog dev"),
    (109, "Reconcile drift logs", None, "review"),
    (110, "Check spare batteries", 106, "backlog"),
)


def metric(value, partial=False):
    money = isinstance(value, str)
    return dict(
        value=value,
        unit="USD" if money else "ms",
        coverage="partial" if partial else "complete",
        reasons=["Incomplete usage coverage" if money else "Incomplete observation"]
        if partial
        else [],
        basis="API-equivalent USD" if money else None,
        pending=False,
        evidence_through_utc="2026-10-08T08:00:00Z"
        if money
        else "2026-10-09T07:00:00Z",
        last_verified_at_utc=None if partial else "2026-10-09T10:00:00Z",
    )


def demo() -> dict:
    stories = []
    for i, title, parent, path in ROWS:
        held = i == 109
        visits = []
        for n, state in enumerate(path.split()):
            kind = "initial" if not n else "normal"
            if state == "done":
                kind = "terminal"
            elif state == "dev" and n > 1:
                kind = "rework"
            visits.append(
                dict(at=f"2026-10-0{n + 1}T10:00:00Z", state=state, kind=kind)
            )
        metrics = {}
        if i == 101:
            metrics = dict(
                actual=metric(12600000),
                direct_actual=metric(1800000),
                descendant_actual=metric(10800000),
                owner_wait=metric(900000),
                working_wall=metric(9200000),
                all_phase_age=metric(345600000),
                direct_cost=metric("0.2400"),
                inclusive_cost=metric("2.3400"),
            )
        elif i == 102:
            metrics = dict(
                actual=metric(3600000),
                direct_actual=metric(3600000),
                owner_wait=metric(0),
                all_phase_elapsed=metric(432000000),
                working_wall=metric(3000000),
                direct_cost=metric("0.6800"),
            )
        elif i == 103:
            metrics = dict(
                actual=metric(2100000, True), direct_cost=metric("0.1200", True)
            )
        evidence = (
            [
                dict(kind=k, summary=v, commit=COMMIT, url=None)
                for k, v in SUMMARIES.items()
            ]
            if i == 101
            else []
        )
        for item in evidence:
            if item["kind"] in DOCUMENTS:
                item["document"] = DOCUMENTS[item["kind"]]
        command = f"codex 'Discuss AITM story {i} using the exported packet from planning tree {TREE}.'"
        stories.append(
            dict(
                id=i,
                title=title,
                parent=parent,
                held=held,
                state=visits[-1]["state"],
                dependencies=[102] if i == 103 else [],
                events=[] if held else visits,
                metrics=metrics,
                evidence=evidence,
                discuss=None if held else command,
            )
        )
        if i == 107:
            stories[-1]["timeline"] = demo_timeline()
    return dict(
        version=1,
        status="ready",
        mode="demo",
        commit=COMMIT,
        tree=TREE,
        freshness="Fictional data · 9 Oct 2026",
        stories=stories,
    )


def demo_timeline():
    """Synthetic projection for the pinned v1 wheel and offline keyboard smoke."""
    start = 1791108000000
    hour = 3600000
    cutoff = start + 2 * hour

    def row(basis, value, unit="ms", **fields):
        return dict(
            basis=basis,
            verified=value,
            unit=unit,
            cutoff_ms=cutoff,
            coverage="complete",
            reasons=[],
            view=fields.pop("view", "inclusive"),
            **fields,
        )

    return dict(
        digest="1" * 64,
        manifest="2" * 64,
        pricing="3" * 64,
        estimate_basis="agent_hours",
        cutoff_ms=cutoff,
        measures=[
            row("gross", 2 * hour),
            row("actual", 2 * hour),
            row("closed_gap", 0),
            row("parked", 0),
            row("user_only", 0),
            row("engaged_wall", hour),
            row("effort", hour, "agent_ms"),
            row("concurrency", "0.5", "ratio"),
            row("overlap", 0, "agent_ms"),
            row("effort", hour, "agent_ms", view="direct"),
            row("occupancy", hour, "agent_ms"),
            row("idle", 0, "agent_ms"),
            row("unclassified", 0, "agent_ms"),
            row("approval", 2 * hour, subject="G1"),
            row("ci", hour),
            row("cached", 200, "tokens"),
            row("new", 800, "tokens"),
            row("output", 250, "tokens"),
            row("estimated", "0.0470", "money", currency="USD"),
            row("billed", "0.0500", "money", currency="USD"),
        ],
        intervals={
            "actual": [[start, cutoff]],
            "engagement:Actor 1": [[start, start + hour]],
            "ci": [[start + hour, cutoff]],
            "approval:G1": [[start, cutoff]],
        },
        gaps=[],
    )
