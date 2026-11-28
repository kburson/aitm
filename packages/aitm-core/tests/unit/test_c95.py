"""Exercise C95 selector policy against exact typed input and the C13 registry."""

from hashlib import sha256
from types import SimpleNamespace

import pytest

from aitm_core.config import CommittedFile
from aitm_core.ext.api import TestSelectorRegistration as SelectorRegistration
from aitm_core.ext.registry import RegistrationError, load_extensions
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import ExtensionConfig
from aitm_core.models.config import TestConfig as VerificationConfig
from aitm_core.models.config import TestSelection as SelectionPolicy
from aitm_core.models.selection import SelectionRequest, SelectorProof
from aitm_core.models.verification import CapturedInput, CaptureManifest
from aitm_core.verification.selection import resolve_test_selection
from tests.unit.test_c13 import extension, slot

SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
BASE = SourceSnapshot(commit="c" * 40, tree="d" * 40)
POLICY = SourceSnapshot(commit="e" * 40, tree="f" * 40)
CONTENT = CommittedFile(".aitm.toml", b"exact fixture policy")
TEST_FILE = "tests/test_core.py"


def fixture(*, on_unavailable="baseline", enabled=("fixture",), selection=True):
    test = VerificationConfig(
        command="uv run pytest",
        inputs=(),
        assurance="captured-export",
        prepare_network="deny",
        selection=SelectionPolicy(strategy="fixture", on_unavailable=on_unavailable)
        if selection
        else None,
    )
    policy = SimpleNamespace(
        revision=POLICY.commit,
        tree=POLICY.tree,
        source=CONTENT,
        config=SimpleNamespace(test=test, extensions=ExtensionConfig(enabled=enabled)),
    )
    manifest = CaptureManifest(
        authority_store="planning",
        story=42,
        attempt="attempt",
        binding="binding",
        generation=1,
        branch="refs/heads/test",
        source=SOURCE,
        policy=POLICY,
        policy_digest=CONTENT.digest,
        declarations=(),
        output_roots=(),
        entries=(
            CapturedInput(
                path=TEST_FILE, origin="tracked", digest="a" * 64, executable=False
            ),
        ),
    )
    return policy, SelectionRequest(base=BASE, manifest=manifest)


def provider(choose, **values):
    return extension(
        "fixture",
        test_selector=SelectorRegistration(
            id="fixture.select", version=1, select=choose
        ),
        **values,
    )


def resolve(policy, request, *declarations):
    return resolve_test_selection(
        request, policy, load_extensions(policy, declarations)
    )


def test_resolved_obligations_remain_bound_and_are_literal_arguments():
    policy, request = fixture()
    obligation = TEST_FILE + "::test_case[with spaces]"
    selector = provider(
        lambda selected: SelectorProof(
            request=selected.digest,
            outcome="selected",
            obligations=(obligation,),
            reason="covered",
        )
    )
    result = resolve(policy, request, selector)
    assert result.mode == "selected"
    assert (
        result.command
        == "uv run pytest -- 'tests/test_core.py::test_case[with spaces]'"
    )
    assert result.obligations == (obligation,)
    assert (result.provider, result.provider_version) == ("fixture.select", "0.1.0")
    assert result.capture_manifest == request.manifest.digest
    assert result.policy_digest == sha256(CONTENT.content).hexdigest()
    assert result.request_digest == request.digest
    assert request.model_copy(update={"base": SOURCE}).digest != request.digest


@pytest.mark.parametrize("source", ["missing", "disabled", "incompatible", "explicit"])
@pytest.mark.parametrize("rule,expected", [("baseline", "baseline"), ("hold", "hold")])
def test_unavailability_obeys_the_committed_policy(source, rule, expected):
    policy, request = fixture(
        on_unavailable=rule, enabled=() if source == "disabled" else ("fixture",)
    )
    declared = (
        ()
        if source == "missing"
        else (
            provider(
                lambda query: SelectorProof(
                    request=query.digest, outcome="unavailable", reason="no map"
                ),
                requires_core=">=999" if source == "incompatible" else ">=0.1,<0.2",
            ),
        )
    )
    result = resolve(policy, request, *declared)
    assert result.mode == expected
    assert result.command == ("uv run pytest" if expected == "baseline" else None)
    assert result.fallback == (expected == "baseline")
    assert result.reason


@pytest.mark.parametrize("outcome", ["selected", "unavailable", "baseline", "failed"])
def test_stale_proof_never_enables_fallback(outcome):
    policy, request = fixture()
    result = resolve(
        policy,
        request,
        provider(
            lambda query: SelectorProof(
                request="0" * 64, outcome=outcome, reason="another capture"
            ),
        ),
    )
    assert result.mode == "failed" and not result.fallback
    assert result.command is None


@pytest.mark.parametrize(
    "obligations", [(), ("../outside.py",), (TEST_FILE, TEST_FILE), (TEST_FILE + "::",)]
)
def test_invalid_obligations_never_enlarge_the_admitted_test_command(obligations):
    policy, request = fixture()
    result = resolve(
        policy,
        request,
        provider(
            lambda query: SelectorProof(
                request=query.digest,
                outcome="selected",
                obligations=obligations,
                reason="invalid",
            ),
        ),
    )
    assert result.mode == "failed" and result.command is None


def test_selector_failure_is_not_unavailability():
    policy, request = fixture()

    def broken(_query):
        raise RuntimeError("bad provider")

    result = resolve(policy, request, provider(broken))
    assert result.mode == "failed" and result.command is None and not result.fallback


def test_unconfigured_selection_keeps_the_authored_baseline():
    policy, request = fixture(selection=False)
    result = resolve(policy, request)
    assert result.mode == "baseline" and not result.fallback
    assert result.command == "uv run pytest"


def test_selector_namespace_cannot_collide_with_a_workflow_slot():
    policy, _ = fixture()
    selector = provider(lambda query: None, capabilities=(slot("fixture.select"),))
    with pytest.raises(RegistrationError, match="duplicate registration"):
        load_extensions(policy, (selector,))


def test_reused_registry_cannot_override_current_committed_disable():
    policy, request = fixture(enabled=())
    former, _ = fixture()
    selector = provider(
        lambda query: SelectorProof(
            request=query.digest,
            outcome="selected",
            obligations=(TEST_FILE,),
            reason="previously enabled",
        )
    )
    decision = resolve_test_selection(
        request, policy, load_extensions(former, (selector,))
    )
    assert decision.mode == "baseline" and decision.fallback
    assert decision.obligations == ()


def test_invalid_typed_provider_result_cannot_be_used_as_unavailability():
    policy, request = fixture()
    selector = provider(
        lambda query: SelectorProof.model_construct(
            request=query.digest, outcome="unavailable", reason=""
        )
    )
    decision = resolve(policy, request, selector)
    assert decision.mode == "failed" and not decision.fallback


def test_exact_explicit_selector_failure_does_not_fallback():
    policy, request = fixture()
    decision = resolve(
        policy,
        request,
        provider(
            lambda query: SelectorProof(
                request=query.digest, outcome="failed", reason="incomplete map"
            )
        ),
    )
    assert decision.mode == "failed" and not decision.fallback
    assert decision.reason == "incomplete map"


def test_full_suite_proof_is_not_unavailability_under_hold_policy():
    policy, request = fixture(on_unavailable="hold")
    decision = resolve(
        policy,
        request,
        provider(
            lambda query: SelectorProof(
                request=query.digest, outcome="baseline", reason="shared input"
            )
        ),
    )
    assert decision.mode == "baseline" and not decision.fallback
    assert decision.command == "uv run pytest" and decision.reason == "shared input"
