"""Pinned report reopening follows the requested immutable artifact."""

import json
from hashlib import sha256
from importlib.resources import files
from pathlib import Path
from uuid import UUID

import pytest
from pinned_cli_fixture import pinned_cli as pinned_cli
from pinned_evidence_fixture import pinned_evidence as pinned_evidence
from test_effort_pinned_inputs import pin as pin_evidence
from test_effort_pinned_inputs import write

from aitm_usage.effort.cli import main
from aitm_usage.effort.pinned_report import (
    ReportUnavailable,
    canonical,
    freeze_report,
    reopen_pinned_report,
    report_path,
    validate_envelope,
)

PROJECT = UUID(int=451)
STORY = 458
RATE = "a" * 64
WINDOW = {
    "window_start_utc": "2026-11-25T00:00:00Z",
    "window_end_utc": "2026-11-26T00:00:00Z",
    "cutoff_utc": "2026-11-26T01:00:00Z",
}


@pytest.fixture
def target(pinned_evidence):
    repo = pinned_evidence(".aitm/stories/004/458", STORY)
    return repo, repo.pin()


def _manifest(pin, rate=RATE):
    return {
        "project": str(PROJECT),
        "story": STORY,
        "planning_commit": pin,
        "window": WINDOW,
        "rate_sha256": rate,
        "inputs": {
            "receipts": [],
            "excluded": [],
            "coverage": [],
            "timing": [],
            "registration": None,
        },
    }


def _report(price="0.00123"):
    return {
        "tokens": {"cached_input": 100, "new_input": 200, "output": 4},
        "api_estimate_usd": price,
        "cost_eligible": False,
        "cost_hold_reasons": ["coverage-unavailable"],
    }


def _publish_in_memory(repo, raw):
    report_id = validate_envelope(raw)["report_id"]
    path = report_path(STORY, report_id)
    write(repo, path, raw)
    return report_id, path, pin_evidence(repo)


def test_exact_reopen_preserves_both_representations_after_repricing(
    pinned_evidence, capsys, monkeypatch
):
    repo = pinned_evidence(".aitm/stories/004/458", STORY)
    pin = pin_evidence(repo)
    original = freeze_report(_manifest(pin), _report())
    assert original == freeze_report(_manifest(pin), _report())
    report_id, _, artifact_commit = _publish_in_memory(repo, original)
    replacement = freeze_report(_manifest(pin, "b" * 64), _report("0.00892"))
    latest_id, _, latest_commit = _publish_in_memory(repo, replacement)
    assert latest_id != report_id and latest_commit != artifact_commit

    def invalid_renderer(*_):
        raise AssertionError("Reopen invoked the current renderer")

    monkeypatch.setattr(
        "aitm_usage.effort.pinned_report._render_text", invalid_renderer
    )
    for mode in ("json", "text"):
        result = main(
            [
                "--project",
                str(PROJECT),
                "story-report-open",
                str(STORY),
                report_id,
                "--repository",
                str(repo),
                "--artifact-commit",
                artifact_commit,
                "--format",
                mode,
            ]
        )
        assert result == 0
        output = capsys.readouterr().out
        envelope = validate_envelope(original)
        if mode == "text":
            assert output == envelope["text"]
        else:
            assert json.loads(output) == envelope["report"]
    with pytest.raises(ReportUnavailable, match="missing"):
        reopen_pinned_report(repo, artifact_commit, PROJECT, STORY, latest_id)


def test_reopen_refuses_corrupt_artifact_and_scope_mismatch(pinned_evidence, capsys):
    repo = pinned_evidence(".aitm/stories/004/458", STORY)
    pin = pin_evidence(repo)
    raw = freeze_report(_manifest(pin), _report())
    report_id, path, artifact_commit = _publish_in_memory(repo, raw)
    with pytest.raises(ReportUnavailable, match="scope"):
        reopen_pinned_report(repo, artifact_commit, UUID(int=4), STORY, report_id)
    write(repo, path, raw.replace(b"0.00123", b"0.00124"))
    corrupt_commit = pin_evidence(repo)
    args = [
        "--project",
        str(PROJECT),
        "story-report-open",
        str(STORY),
        report_id,
        "--repository",
        str(repo),
        "--artifact-commit",
        corrupt_commit,
        "--format",
        "text",
    ]
    assert main(args) == 3
    assert "unavailable" in capsys.readouterr().err
    assert reopen_pinned_report(
        repo, artifact_commit, PROJECT, STORY, report_id
    ) == json.loads(raw)


def test_cli_requires_exact_pin_database_only_on_private_commands(
    pinned_evidence, capsys
):
    repo = pinned_evidence(".aitm/stories/004/458", STORY)
    pin = pin_evidence(repo)
    report_id, _, _ = _publish_in_memory(repo, freeze_report(_manifest(pin), _report()))
    assert (
        main(
            [
                "--project",
                str(PROJECT),
                "story-report-open",
                str(STORY),
                report_id,
                "--repository",
                str(repo),
                "--artifact-commit",
                "HEAD",
                "--format",
                "json",
            ]
        )
        == 2
    )
    assert "immutable" in capsys.readouterr().err
    with pytest.raises(SystemExit, match="2"):
        main(["--project", str(PROJECT), "report", "--story", str(STORY)])
    assert "--database" in capsys.readouterr().err


def test_validation_rejects_noncanonical_bytes_and_external_paths():
    pin = "1" * 40
    raw = freeze_report(_manifest(pin), _report())
    with pytest.raises(ValueError):
        validate_envelope(raw + b" ")
    manifest = _manifest(pin)
    manifest["inputs"] = {"path": str(Path("/Users/private/session.jsonl"))}
    with pytest.raises(ValueError):
        freeze_report(manifest, _report())


def test_publisher_refuses_rehashed_text_outside_its_renderer():
    pin = "1" * 40
    envelope = json.loads(freeze_report(_manifest(pin), _report()))
    envelope.pop("report_id")
    envelope["text"] = "Unexpected unreviewed text\n"
    envelope["digests"]["text"] = sha256(envelope["text"].encode()).hexdigest()
    envelope["report_id"] = sha256(canonical(envelope)).hexdigest()
    candidate = canonical(envelope)
    assert validate_envelope(candidate)["text"] == envelope["text"]
    with pytest.raises(ValueError, match="producer renderer"):
        validate_envelope(candidate, for_publication=True)


def test_reopen_rejects_report_path_with_special_mode(target):
    repo, pin = target
    raw = freeze_report(_manifest(pin), _report())
    report_id, path, first = _publish_in_memory(repo, raw)
    repo.write("external.json", raw)
    repo.write(path, raw, mode="120000")
    replaced = repo.pin()
    with pytest.raises(ReportUnavailable, match="mode"):
        reopen_pinned_report(repo, replaced, PROJECT, STORY, report_id)
    assert reopen_pinned_report(repo, first, PROJECT, STORY, report_id) == json.loads(
        raw
    )


def test_public_cli_redirects_canonical_bytes_in_fresh_process(target, pinned_cli):
    repo, pin = target
    rate_card = files("aitm_usage").joinpath(
        "rates/effort/2026-11-25-sol-standard.json"
    )
    digest = sha256(rate_card.read_bytes()).hexdigest()
    command = ("--project", str(PROJECT))
    raw = pinned_cli(
        repo,
        *command,
        "story-report-build",
        str(STORY),
        "--repository",
        str(repo),
        "--planning-commit",
        pin,
        "--window-start",
        WINDOW["window_start_utc"],
        "--window-end",
        WINDOW["window_end_utc"],
        "--cutoff",
        WINDOW["cutoff_utc"],
        "--rate-card",
        str(rate_card),
        "--rate-sha256",
        digest,
    )
    report_id, _, artifact_commit = _publish_in_memory(repo, raw)
    report = validate_envelope(raw)
    assert report["report"]["cost_eligible"] is False
    for view, expected in (
        ("json", canonical(report["report"])),
        ("text", report["text"].encode()),
    ):
        assert (
            pinned_cli(
                repo,
                *command,
                "story-report-open",
                str(STORY),
                report_id,
                "--repository",
                str(repo),
                "--artifact-commit",
                artifact_commit,
                "--format",
                view,
            )
            == expected
        )


@pytest.mark.parametrize(
    "changes,message",
    [
        ({"story": 0}, "positive integer"),
        ({"project": "00000000-0000-0000-0000-00000000000A"}, "canonical project UUID"),
        ({"rate_sha256": "latest"}, "Invalid rate or evidence pin"),
        (
            {"window": WINDOW | {"window_start_utc": "2026-11-25"}},
            "requires UTC timestamps",
        ),
        (
            {"window": WINDOW | {"window_start_utc": "2026-11-25T12:00:00-08:00"}},
            "requires UTC timestamps",
        ),
        (
            {"window": WINDOW | {"window_end_utc": "2026-11-23T00:00:00Z"}},
            "Invalid report window or cutoff",
        ),
    ],
)
def test_freeze_requires_a_canonical_project_window_and_rate_pin(changes, message):
    from aitm_usage.effort.store import EffortError

    with pytest.raises(EffortError, match=message):
        freeze_report(_manifest("1" * 40) | changes, _report())


def test_report_artifact_path_requires_full_content_identity():
    from aitm_usage.effort.store import EffortError

    with pytest.raises(EffortError, match="Report ID must be an exact SHA-256"):
        report_path(STORY, "latest")


@pytest.mark.parametrize(
    "group,value,message",
    [
        ("receipts", {}, "Invalid pinned evidence list"),
        (
            "coverage",
            [{"path": ".aitm/stories/004/458/wrong.json", "sha256": "a" * 64}],
            "Invalid pinned evidence category path",
        ),
        (
            "timing",
            [
                {
                    "path": ".aitm/stories/004/458/attachments/timing/example.json",
                    "sha256": "a" * 64,
                }
            ]
            * 2,
            "Duplicate pinned evidence path",
        ),
        (
            "timing",
            [
                {
                    "path": ".aitm/stories/004/466/attachments/timing/example.json",
                    "sha256": "a" * 64,
                }
            ],
            "Invalid pinned evidence descriptor",
        ),
        (
            "timing",
            [
                {
                    "path": ".aitm/stories/004/458/../attachments/timing/example.json",
                    "sha256": "a" * 64,
                }
            ],
            "Unsafe or unsupported pinned report data",
        ),
        (
            "receipts",
            [
                {
                    "path": ".aitm/stories/004/458/not-a-receipt.json",
                    "sha256": "a" * 64,
                    "identity": "a" * 64,
                    "revision": 1,
                }
            ],
            "Invalid exact receipt descriptor",
        ),
        (
            "excluded",
            [
                {
                    "path": f".aitm/stories/004/458/attachments/effort/session/{'a' * 64}-r1.json",
                    "sha256": "a" * 64,
                    "identity": "a" * 64,
                    "revision": 1,
                    "reason": "two words",
                }
            ],
            "Invalid exclusion reason",
        ),
        (
            "registration",
            {"path": ".aitm/stories/004/458/copy.jsonl", "sha256": "a" * 64},
            "Invalid pinned story event path",
        ),
    ],
)
def test_report_refuses_cross_scope_and_conflicting_evidence_descriptors(
    group, value, message
):
    from aitm_usage.effort.store import EffortError

    manifest = _manifest("1" * 40)
    manifest["inputs"][group] = value
    with pytest.raises(EffortError, match=message):
        freeze_report(manifest, _report())


@pytest.mark.parametrize(
    "changes,message",
    [
        ({"private": "unexpected"}, "Unexpected pinned report totals"),
        (
            {"tokens": {"cached_input": 100, "new_input": False, "output": 4}},
            "Invalid report token totals",
        ),
        (
            {"api_estimate_coverage": {"status": "complete", "known_turns": False}},
            "Invalid report measurement coverage",
        ),
        ({"turns": {}}, "Invalid report turn list"),
        ({"api_estimate_usd": "01"}, "Invalid report API equivalent"),
        ({"cost_eligible": True}, "Invalid report Cost disposition"),
        (
            {"provider_reported_grok_usd_ticks": ["http://private/host"]},
            "Unsafe or unsupported pinned report data",
        ),
        ({"engagement_us": [[[[[[[[[[[[[1]]]]]]]]]]]]]}, "too deeply nested"),
    ],
)
def test_report_refuses_unreconciled_totals_and_unsafe_report_values(changes, message):
    from aitm_usage.effort.store import EffortError

    with pytest.raises(EffortError, match=message):
        freeze_report(_manifest("1" * 40), _report() | changes)


def test_report_turns_must_match_the_exact_receipt_identifiers():
    from test_effort_pinned_publication import envelope

    from aitm_usage.effort.store import EffortError

    value = json.loads(envelope("1" * 40))
    report = value["report"]
    bad_provider = report["turns"][0] | {"provider": "fixture"}
    with pytest.raises(EffortError, match="Invalid report turn identifier or role"):
        freeze_report(value["manifest"], report | {"turns": [bad_provider]})
    wrong_identity = report["turns"][0] | {"identity": "a" * 64}
    with pytest.raises(EffortError, match="turns differ from the exact receipt pins"):
        freeze_report(value["manifest"], report | {"turns": [wrong_identity]})


@pytest.mark.parametrize(
    "fault,message",
    [
        ("empty", "byte limit"),
        ("malformed", "Invalid pinned report envelope"),
        ("unterminated-text", "Invalid frozen report text"),
        ("wrong-id", "identity mismatch"),
    ],
)
def test_reopen_refuses_modified_or_malformed_frozen_envelopes(fault, message):
    from aitm_usage.effort.store import EffortError

    valid = freeze_report(_manifest("1" * 40), _report())
    if fault == "empty":
        invalid = b""
    elif fault == "malformed":
        invalid = b"{"
    else:
        envelope = json.loads(valid)
        if fault == "unterminated-text":
            envelope["text"] = envelope["text"].rstrip("\n")
        else:
            envelope["report_id"] = "a" * 64
        invalid = canonical(envelope)
    with pytest.raises(EffortError, match=message):
        validate_envelope(invalid)
