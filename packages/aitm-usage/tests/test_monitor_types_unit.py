from dataclasses import replace
from datetime import UTC, datetime

import pytest
from test_effort_trail import ref

from aitm_usage import monitor_types as mt
from aitm_usage.types import Availability, BoundaryKind, DiagnosticCode, TokenCounts

WHEN = datetime(2026, 12, 6, tzinfo=UTC)


def codex_observation():
    return mt.MonitorObservation(
        mt.MonitorProvider.CODEX,
        mt.NativeSurface.CODEX_CLI_LINUX,
        WHEN,
        mt.ObservationTimeBasis.NATIVE_COMPLETION,
        TokenCounts(total_tokens=5),
        Availability.COMPLETE,
    )


def grok_observation():
    return mt.GrokObservation(
        mt.MonitorProvider.GROK,
        mt.NativeSurface.GROK_BUILD_MACOS,
        WHEN,
        mt.ObservationTimeBasis.NATIVE_COMPLETION,
        mt.GrokTokenCounts(output_tokens=5),
        Availability.COMPLETE,
    )


@pytest.mark.parametrize(
    "options,message",
    [
        ({"provider": mt.MonitorProvider.CLAUDE}, "native surface disagree"),
        ({"model": mt.MonitorModel.GROK_4_7}, "requires a Grok observation"),
        ({"observed_at": None}, "time and time basis disagree"),
    ],
)
def test_monitor_observation_rejects_mismatched_evidence(options, message):
    with pytest.raises(ValueError, match=message):
        replace(codex_observation(), **options)


@pytest.mark.parametrize(
    "options,message",
    [
        ({"provider": mt.MonitorProvider.CODEX}, "Invalid Grok provider"),
        ({"observed_at": None}, "time and time basis disagree"),
        ({"observed_at": WHEN.replace(tzinfo=None)}, "time and time basis disagree"),
    ],
)
def test_grok_observation_refuses_an_unqualified_surface_or_clock(options, message):
    with pytest.raises(ValueError, match=message):
        replace(grok_observation(), **options)


def test_unknown_grok_clock_is_retained_without_a_timestamp():
    unknown = replace(
        grok_observation(), observed_at=None, time_basis=mt.ObservationTimeBasis.UNKNOWN
    )
    assert unknown.time_basis is mt.ObservationTimeBasis.UNKNOWN
    assert unknown.observed_at is None


def test_native_grok_boundary_is_a_provider_turn():
    boundary = mt.GrokBoundary(
        ref("stream"), ref("session"), 1, ref("boundary"), ref("receipt")
    )
    assert boundary.provider is mt.MonitorProvider.GROK
    assert boundary.kind is BoundaryKind.TURN


@pytest.mark.parametrize(
    "options,message",
    [
        ({"snapshot_dispute": "foreign"}, "Invalid Grok snapshot dispute"),
        ({"observation": None}, "can retain only lineage"),
        ({"native_content_ref": None}, "evidence disagrees"),
        ({"observed_at": WHEN.replace(year=2025)}, "evidence disagrees"),
    ],
)
def test_grok_completion_rejects_inconsistent_evidence(options, message):
    completed = mt.GrokCompletion(
        ref("key"),
        1,
        WHEN,
        grok_observation(),
        ref("bytes"),
        ref("receipt"),
        DiagnosticCode.IDENTITY_CONFLICT,
    )
    with pytest.raises(ValueError, match=message):
        replace(completed, **options)


def test_monitor_revision_rejects_other_wire_formats():
    with pytest.raises(ValueError, match="Unsupported monitor revision format"):
        mt.MonitorRevision(ref("row"), 1, codex_observation(), format="fixture/v2")
