from unittest.mock import Mock

import pytest

from aitm_core.cli import local_checks as cli
from aitm_core.models.common import LocalOutcome


@pytest.mark.parametrize("route", ["inspect", "check", "verify"])
@pytest.mark.parametrize(
    "args",
    [
        (),
        ("1",),
        ("1", "--profile", "relative"),
        ("1", "--profile", "/missing", "--profile", "/missing"),
        ("1", "--command", "true"),
    ],
)
def test_refuse_missing_or_ambiguous_session(route, args):
    factory = Mock()
    result = cli.handle(("local", route), args, reader_factory=factory)
    assert result.exit_code != 0 and not factory.called


@pytest.mark.parametrize(
    "status,outcome",
    [
        ("current", LocalOutcome.COMPLETED),
        ("failed", LocalOutcome.REFUSED),
        ("stale", LocalOutcome.CONFLICT),
        ("unavailable", LocalOutcome.UNAVAILABLE),
    ],
)
def test_distinct_outcomes(status, outcome):
    result = cli.result(cli.Assessment(status))
    assert result.local == outcome
    assert (result.exit_code == 0) == (status == "current")
    assert status in result.evidence[0]
