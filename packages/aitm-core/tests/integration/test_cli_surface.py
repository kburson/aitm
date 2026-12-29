"""Qualify the installed Core CLI routes and their accepted witnesses."""

import argparse
import json
import os
import pty
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from hashlib import sha256
from importlib import import_module
from importlib.metadata import distribution
from json import loads
from os import close, openpty, write
from pathlib import Path
from subprocess import PIPE, Popen, TimeoutExpired
from sys import executable
from tempfile import TemporaryDirectory
from typing import Literal
from unittest.mock import patch

import pytest

from aitm_core.cli import catalog
from aitm_core.events import core_reducers, fold
from aitm_core.models.binding import Binding, EntityRef
from aitm_core.models.operations import story_event_path
from aitm_core.relationships import read_graph
from aitm_core.rules.trips import current_attempt
from aitm_core.setup.init import _active_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from tests.integration.test_c08 import git
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c61 import _coords, _root
from tests.integration.test_core_walk import FixturePolicy, LocalWalk, _isolated_git
from tests.integration.test_local_pickup import EXECUTABLE, completed
from tests.integration.test_provisional_plan import accept_provisional_plan


def _expect(name, options, exit_status, outcome, message):
    return name, {
        "options": options,
        "invalid": {"exit": exit_status, "local": outcome, "evidence": message},
    }


# Independently transcribed C67 route expectations.
REQUIRED_ROUTES = (
    _expect(
        "init",
        (
            "--planning-branch",
            "--local",
            "--default-branch",
            "--review-policy",
            "--reconfigure",
        ),
        3,
        "integrity-error",
        "unrecognized arguments: --aitm-c67-unrecognized-fixture-option",
    ),
    _expect("metrics", (), 5, "unavailable", "unsupported_timing"),
    _expect(
        "doctor",
        (),
        5,
        "unavailable",
        "Run aitm doctor from the desired repository worktree.",
    ),
    _expect(
        "planning validate",
        (),
        3,
        "integrity-error",
        "unrecognized arguments: --aitm-c67-unrecognized-fixture-option",
    ),
    _expect(
        "planning repair",
        (),
        3,
        "integrity-error",
        "the following arguments are required: --expected-tip",
    ),
    _expect(
        "index rebuild",
        (),
        3,
        "integrity-error",
        "unrecognized arguments: --aitm-c67-unrecognized-fixture-option",
    ),
    _expect(
        "show",
        ("--refresh",),
        3,
        "integrity-error",
        "the following arguments are required: story",
    ),
    _expect(
        "list",
        ("--refresh",),
        3,
        "integrity-error",
        "unrecognized arguments: --aitm-c67-unrecognized-fixture-option",
    ),
    _expect(
        "search",
        ("--refresh",),
        3,
        "integrity-error",
        "the following arguments are required: terms",
    ),
    _expect(
        "reconcile-housekeeping",
        ("--refresh", "--choice", "--decision"),
        3,
        "integrity-error",
        "the following arguments are required: story, --decision",
    ),
    _expect(
        "explain",
        ("--refresh",),
        3,
        "integrity-error",
        "the following arguments are required: story",
    ),
    _expect(
        "idea add",
        (),
        3,
        "integrity-error",
        "the following arguments are required: title",
    ),
    _expect(
        "idea open",
        (),
        3,
        "integrity-error",
        "the following arguments are required: handle, --session",
    ),
    _expect(
        "idea list",
        (),
        3,
        "integrity-error",
        "unrecognized arguments: --aitm-c67-unrecognized-fixture-option",
    ),
    _expect(
        "draft new",
        (),
        3,
        "integrity-error",
        "the following arguments are required: title",
    ),
    _expect(
        "draft list",
        (),
        3,
        "integrity-error",
        "unrecognized arguments: --aitm-c67-unrecognized-fixture-option",
    ),
    _expect(
        "draft open",
        (),
        3,
        "integrity-error",
        "the following arguments are required: handle, --session",
    ),
    _expect(
        "draft discard",
        (),
        3,
        "integrity-error",
        "the following arguments are required: handle, --reason",
    ),
    _expect(
        "graduate",
        ("--kind", "--parent"),
        3,
        "integrity-error",
        "the following arguments are required: --draft",
    ),
    _expect(
        "graduate resume",
        (),
        3,
        "integrity-error",
        "the following arguments are required: operation",
    ),
    _expect(
        "decompose",
        ("--entry", "--expected-plan"),
        3,
        "integrity-error",
        "the following arguments are required: story, --expected-plan, --entry",
    ),
    _expect(
        "describe",
        ("--title", "--as", "--want", "--so-that", "--scope-file"),
        3,
        "integrity-error",
        "the following arguments are required: story, --title, --as, --want, --so-that, --scope-file",
    ),
    _expect(
        "link",
        (),
        3,
        "integrity-error",
        "the following arguments are required: story",
    ),
    _expect(
        "discuss",
        (),
        3,
        "integrity-error",
        "the following arguments are required: story",
    ),
    _expect(
        "bind",
        ("--implementation", "--deliverable", "--evidence", "--recover"),
        3,
        "integrity-error",
        "the following arguments are required: story, --session",
    ),
    _expect(
        "unbind",
        ("--entity",),
        3,
        "integrity-error",
        "unrecognized arguments: --aitm-c67-unrecognized-fixture-option",
    ),
    _expect(
        "sync",
        ("--entity", "--push", "--reconcile"),
        3,
        "integrity-error",
        "unrecognized arguments: --aitm-c67-unrecognized-fixture-option",
    ),
    _expect(
        "actions retry",
        (),
        3,
        "integrity-error",
        "Provide the story, origin operation, owner, action ID, target version and owner version.",
    ),
    _expect(
        "attempt reconcile",
        (),
        1,
        "refused",
        "the following arguments are required: --story, --attempt, --attempt-generation, --binding, --generation, --session",
    ),
    _expect(
        "estimate",
        (),
        1,
        "refused",
        "the following arguments are required: --story, --phase, --hours, --size, --priority, --source, --rationale, --binding, --generation, --session",
    ),
    _expect(
        "jit",
        (),
        1,
        "refused",
        "the following arguments are required: --story, --attempt, --attempt-generation, --baseline, --coverage, --binding, --generation, --session",
    ),
    _expect(
        "split",
        ("--reason", "--scope-file"),
        3,
        "integrity-error",
        "the following arguments are required: story, --binding, --generation, --session, --reason, --scope-file",
    ),
    _expect(
        "promote",
        ("--to", "--target"),
        3,
        "integrity-error",
        "the following arguments are required: story, --binding, --generation, --session",
    ),
    _expect(
        "demote",
        ("--to", "--reason", "--target"),
        3,
        "integrity-error",
        "the following arguments are required: story, --binding, --generation, --session",
    ),
    _expect(
        "abandon",
        (),
        3,
        "integrity-error",
        "the following arguments are required: story, --binding, --generation, --session, --reason",
    ),
    _expect(
        "supersede",
        ("--replacement",),
        3,
        "integrity-error",
        "the following arguments are required: story, --binding, --generation, --session, --reason, --replacement",
    ),
    _expect(
        "duplicate",
        ("--of", "--replacement"),
        3,
        "integrity-error",
        "the following arguments are required: story, --binding, --generation, --session, --reason, --replacement/--of",
    ),
    _expect(
        "design exempt",
        (),
        1,
        "refused",
        "the following arguments are required: --story, --binding, --generation, --session",
    ),
    _expect(
        "design accept",
        ("--review",),
        3,
        "integrity-error",
        "the following arguments are required: --story, --doc, --binding, --generation, --session, --review",
    ),
    _expect(
        "plan accept",
        ("--review",),
        3,
        "integrity-error",
        "the following arguments are required: --story, --doc, --binding, --generation, --session, --review",
    ),
    _expect(
        "review open",
        (),
        3,
        "integrity-error",
        "the following arguments are required: --anchor, --story, --doc, --level",
    ),
    _expect(
        "review turn",
        ("--record", "--response"),
        3,
        "integrity-error",
        "the following arguments are required: --anchor, --record, --response",
    ),
    _expect(
        "review complete",
        (),
        3,
        "integrity-error",
        "the following arguments are required: --anchor, --record, --bundle, --identity-map",
    ),
    _expect(
        "review import",
        ("--story", "--doc"),
        3,
        "integrity-error",
        "the following arguments are required: --story, --doc, --binding, --generation, --session, folder, --expected-base",
    ),
    _expect(
        "test prepare",
        ("--offline",),
        1,
        "refused",
        "the following arguments are required: story, --binding, --generation, --session",
    ),
    _expect(
        "test",
        (),
        1,
        "refused",
        "the following arguments are required: story, --binding, --generation, --session",
    ),
    _expect(
        "review pass",
        ("--evidence",),
        1,
        "refused",
        "the following arguments are required: --story, --evidence, --identity-map, --binding, --generation, --session",
    ),
    _expect(
        "review changes",
        ("--evidence",),
        1,
        "refused",
        "the following arguments are required: --story, --evidence, --identity-map, --binding, --generation, --session",
    ),
    _expect(
        "deliverable add",
        (),
        1,
        "refused",
        "the following arguments are required: --story, --binding, --generation, --session, --path",
    ),
    _expect(
        "deliverable validate",
        (),
        1,
        "refused",
        "the following arguments are required: --story, --binding, --generation, --session",
    ),
    _expect(
        "deliver",
        (),
        1,
        "refused",
        "the following arguments are required: --story, --binding, --generation, --session",
    ),
    _expect(
        "signoff",
        ("--retro", "--confidence"),
        1,
        "refused",
        "the following arguments are required: --binding, --generation, --session, --retro, --confidence",
    ),
    _expect(
        "evidence delivery-source",
        ("--commit",),
        1,
        "refused",
        "the following arguments are required: story",
    ),
    _expect(
        "evidence reconcile",
        (),
        1,
        "refused",
        "the following arguments are required: --binding, --generation, --session",
    ),
    _expect(
        "reopen",
        ("--for", "--reason"),
        1,
        "refused",
        "the following arguments are required: story, --for, --reason, --session",
    ),
    _expect(
        "expand",
        ("--kind", "--draft", "--reason"),
        1,
        "refused",
        "the following arguments are required: story, --kind, --draft, --reason, --binding, --generation, --session",
    ),
    _expect(
        "trip decide",
        ("--decision", "--analysis", "--rationale", "--expansion"),
        1,
        "refused",
        "the following arguments are required: story, --decision, --analysis, --rationale, --binding, --generation, --session",
    ),
    _expect(
        "pivot",
        (),
        1,
        "refused",
        "the following arguments are required: story, --reason, --scope-change",
    ),
    _expect(
        "migrate v0",
        ("--dry-run", "--prepare", "--expected-tip", "--apply"),
        1,
        "refused",
        "Use migrate v0 --dry-run --tip COMMIT or --prepare/--apply --expected-tip COMMIT.",
    ),
    _expect(
        "decompose reconcile",
        (),
        3,
        "integrity-error",
        "the following arguments are required: story, --expected-plan, --expected-source",
    ),
)


type WitnessKind = Literal[
    "installed_pytest",
    "in_process_cli",
    "domain_fixture",
    "disposable_installed_receipt",
    "historical_installed_receipt",
]
type CliWitness = tuple[WitnessKind, str]

PYTEST_WITNESS_KINDS = frozenset(
    {"installed_pytest", "in_process_cli", "domain_fixture"}
)

# Each entry describes the positive assertion's own scope. A fixture locator or
# collected selector never records a passing execution on its own.
POSITIVE_WITNESSES: dict[str, tuple[CliWitness, ...]] = {
    "init": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        ("disposable_installed_receipt", "init-tty"),
        (
            "in_process_cli",
            "unit/test_c11_workflow.py::test_reconfigure_continuity_preserves_history_and_refuses_a_forged_anchor",
        ),
    ),
    "metrics": (
        (
            "in_process_cli",
            "unit/test_metrics_close.py::test_metrics_cli_host_commands",
        ),
    ),
    "doctor": (
        (
            "in_process_cli",
            "unit/test_c36.py::test_doctor_and_bootstrap_project_selected_capability_without_native_launch",
        ),
    ),
    "planning validate": (
        (
            "in_process_cli",
            "unit/test_c10_workflow.py::test_maximal_prefix_is_independently_recomputed",
        ),
    ),
    "planning repair": (
        (
            "in_process_cli",
            "unit/test_c10_workflow.py::test_maximal_prefix_is_independently_recomputed",
        ),
    ),
    "index rebuild": (
        (
            "in_process_cli",
            "unit/test_c18_workflow.py::test_queries_pin_freshness_without_transport",
        ),
        ("disposable_installed_receipt", "index-rebuild"),
    ),
    "show": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_default_publication_pending",
        ),
        (
            "installed_pytest",
            "integration/test_provisional_plan.py::test_provisional_plan_sync_review_and_accept",
        ),
    ),
    "list": (
        ("disposable_installed_receipt", "list-refresh"),
        (
            "in_process_cli",
            "unit/test_c18_workflow.py::test_queries_pin_freshness_without_transport",
        ),
    ),
    "search": (
        (
            "in_process_cli",
            "unit/test_c18_workflow.py::test_queries_pin_freshness_without_transport",
        ),
    ),
    "reconcile-housekeeping": (
        ("in_process_cli", "unit/test_housekeeping_drift.py::test_scoped_release"),
    ),
    "explain": (
        (
            "installed_pytest",
            "integration/test_explain_directives.py::test_explain_current_registered_directive",
        ),
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_provisional_attempt",
        ),
        (
            "in_process_cli",
            "unit/test_c78_workflow.py::test_explain_reports_actions_and_explicit_refresh_repins",
        ),
    ),
    "idea add": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        ("disposable_installed_receipt", "idea-add"),
    ),
    "idea open": (
        ("disposable_installed_receipt", "idea-open"),
        ("in_process_cli", "unit/test_c74_workflow.py::test_entity_authoring"),
    ),
    "idea list": (
        ("disposable_installed_receipt", "idea-list"),
        (
            "in_process_cli",
            "unit/test_c19_intake.py::test_idea_cli_forwards_tags_and_returns_the_unnumbered_entity",
        ),
    ),
    "draft new": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
    ),
    "draft list": (
        ("disposable_installed_receipt", "draft-list"),
        (
            "domain_fixture",
            "unit/test_c19_intake.py::test_live_draft_listing_ignores_foreign_documents_and_rejects_incomplete_intake",
        ),
    ),
    "draft open": (
        ("in_process_cli", "unit/test_c74_workflow.py::test_entity_authoring"),
    ),
    "draft discard": (
        ("in_process_cli", "unit/test_c74_workflow.py::test_entity_authoring"),
    ),
    "graduate": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        ("disposable_installed_receipt", "graduate-parent"),
    ),
    "graduate resume": (
        (
            "in_process_cli",
            "unit/test_story_cli_authority.py::test_story_external_reservation_and_resume_use_verified_readback",
        ),
        (
            "in_process_cli",
            "unit/test_story_cli_authority.py::test_local_graduation_resumes_only_the_same_scope",
        ),
    ),
    "decompose": (
        (
            "in_process_cli",
            "unit/test_c75_workflow.py::test_decompose_issues_one_child_and_pins_reciprocal_dependencies",
        ),
    ),
    "describe": (
        (
            "in_process_cli",
            "unit/test_c11_workflow.py::test_hosted_bootstrap_waits_for_landed_policy_and_retained_publication",
        ),
    ),
    "link": (("disposable_installed_receipt", "link"),),
    "discuss": (
        (
            "in_process_cli",
            "unit/test_c18_workflow.py::test_queries_pin_freshness_without_transport",
        ),
    ),
    "bind": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        ("installed_pytest", "integration/test_c45.py::test_spike_cli_walk[managed]"),
        (
            "installed_pytest",
            "integration/test_c61.py::test_evidence_only_rerun[local-rerun]",
        ),
        (
            "installed_pytest",
            "integration/test_provisional_implementation.py::test_provisional_implementation_adoption",
        ),
        (
            "installed_pytest",
            "integration/test_c16.py::test_installed_spike_pickup_with_hosted_code_and_planning",
        ),
    ),
    "unbind": (
        ("in_process_cli", "unit/test_c74_workflow.py::test_entity_authoring"),
        ("in_process_cli", "unit/test_c16_workflow.py::test_binding_generation"),
    ),
    "sync": (
        (
            "installed_pytest",
            "integration/test_provisional_plan.py::test_provisional_plan_sync_review_and_accept",
        ),
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_authored_sync_and_late_activation",
        ),
        ("in_process_cli", "unit/test_c17_workflow.py::test_sync_and_reconcile"),
        ("in_process_cli", "unit/test_c74_workflow.py::test_entity_authoring"),
    ),
    "actions retry": (
        (
            "in_process_cli",
            "unit/test_c43_workflow.py::test_installed_sync_replays_a_published_action_after_restart",
        ),
    ),
    "attempt reconcile": (
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_provisional_attempt",
        ),
        (
            "installed_pytest",
            "integration/test_provisional_implementation.py::test_provisional_implementation_adoption",
        ),
    ),
    "estimate": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        (
            "in_process_cli",
            "unit/test_c27.py::test_estimate_cli_defaults_to_clock_and_accepts_explicit_effort",
        ),
    ),
    "jit": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        (
            "installed_pytest",
            "integration/test_c16.py::test_installed_spike_pickup_with_hosted_code_and_planning",
        ),
    ),
    "split": (
        (
            "in_process_cli",
            "unit/test_c71_workflow.py::test_installed_split_publishes_scope_and_invalidations_in_one_commit",
        ),
    ),
    "promote": (
        (
            "installed_pytest",
            "integration/test_spike_source_review.py::test_installed_review_stops_only_on_exact_current_test_to_review_proof[False]",
        ),
        (
            "installed_pytest",
            "integration/test_spike_source_review.py::test_installed_review_stops_only_on_exact_current_test_to_review_proof[True]",
        ),
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[parkingless]",
        ),
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[housekeeping]",
        ),
    ),
    "demote": (
        (
            "installed_pytest",
            "integration/test_spike_source_review.py::test_installed_review_stops_only_on_exact_current_test_to_review_proof[False]",
        ),
        (
            "installed_pytest",
            "integration/test_spike_source_review.py::test_installed_review_stops_only_on_exact_current_test_to_review_proof[True]",
        ),
    ),
    "abandon": (
        ("disposable_installed_receipt", "abandon"),
        (
            "domain_fixture",
            "unit/test_c29_kinds.py::test_nondelivery_requires_reason_and_applicable_replacement_then_uses_typed_terminal[abandoned]",
        ),
    ),
    "supersede": (("disposable_installed_receipt", "supersede"),),
    "duplicate": (
        ("disposable_installed_receipt", "duplicate"),
        (
            "in_process_cli",
            "unit/test_c29_workflow.py::test_installed_epic_uses_accepted_scope_and_explicit_nondelivery",
        ),
    ),
    "design exempt": (
        (
            "in_process_cli",
            "unit/test_design_exemption.py::test_bound_cli_records_missing_reason",
        ),
    ),
    "design accept": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        (
            "in_process_cli",
            "unit/test_c26_workflow.py::test_own_design_acceptance_requires_current_assurance",
        ),
    ),
    "plan accept": (
        (
            "installed_pytest",
            "integration/test_provisional_plan.py::test_provisional_plan_sync_review_and_accept",
        ),
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
    ),
    "review open": (
        (
            "in_process_cli",
            "integration/test_review_import.py::test_review_import_normalizes_live_and_backfill_once",
        ),
        ("in_process_cli", "unit/test_c25_workflow.py::test_live_backfill_same_fact"),
    ),
    "review turn": (
        (
            "in_process_cli",
            "integration/test_review_import.py::test_review_import_normalizes_live_and_backfill_once",
        ),
        ("in_process_cli", "unit/test_c25_workflow.py::test_live_backfill_same_fact"),
    ),
    "review complete": (
        ("in_process_cli", "unit/test_c25_workflow.py::test_live_backfill_same_fact"),
    ),
    "review import": (
        (
            "installed_pytest",
            "integration/test_provisional_plan.py::test_provisional_plan_sync_review_and_accept",
        ),
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        (
            "in_process_cli",
            "integration/test_review_import.py::test_review_import_normalizes_live_and_backfill_once",
        ),
    ),
    "test prepare": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        (
            "installed_pytest",
            "integration/test_c61.py::test_evidence_only_rerun[local-rerun]",
        ),
        (
            "in_process_cli",
            "unit/test_provision_workflow.py::test_prepare_cli_keeps_shared_planning_and_reports_offline_evidence",
        ),
        ("historical_installed_receipt", "test-prepare-warm-offline"),
    ),
    "test": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        (
            "installed_pytest",
            "integration/test_c61.py::test_evidence_only_rerun[local-rerun]",
        ),
        ("installed_pytest", "integration/test_c45.py::test_spike_cli_walk[managed]"),
    ),
    "review pass": (
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_authored_sync_and_late_activation",
        ),
        ("installed_pytest", "integration/test_c45.py::test_spike_cli_walk[managed]"),
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_evidence_only_rerun",
        ),
    ),
    "review changes": (
        (
            "in_process_cli",
            "unit/test_c38.py::test_required_changes_resume_clock_and_time_limit_beats_new_pass",
        ),
    ),
    "deliverable add": (
        (
            "installed_pytest",
            "integration/test_c45.py::test_spike_cli_walk[format-only]",
        ),
        ("installed_pytest", "integration/test_c45.py::test_spike_cli_walk[managed]"),
    ),
    "deliverable validate": (
        (
            "installed_pytest",
            "integration/test_c45.py::test_spike_cli_walk[format-only]",
        ),
        ("installed_pytest", "integration/test_c45.py::test_spike_cli_walk[managed]"),
    ),
    "deliver": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        ("installed_pytest", "integration/test_c45.py::test_spike_cli_walk[managed]"),
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_evidence_only_rerun",
        ),
    ),
    "signoff": (
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[default]",
        ),
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[parkingless]",
        ),
        (
            "installed_pytest",
            "integration/test_core_walk.py::test_complete_cli_walk[housekeeping]",
        ),
        ("installed_pytest", "integration/test_c45.py::test_spike_cli_walk[managed]"),
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_evidence_only_rerun",
        ),
    ),
    "evidence delivery-source": (
        (
            "installed_pytest",
            "integration/test_c100.py::test_installed_configured_hosted_rework_and_closeout",
        ),
        (
            "in_process_cli",
            "unit/test_delivery_source_readback.py::test_installed_route_requires_fresh_shared_ancestry",
        ),
    ),
    "evidence reconcile": (
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_authored_sync_and_late_activation",
        ),
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_evidence_only_rerun",
        ),
        (
            "installed_pytest",
            "integration/test_c61.py::test_evidence_only_rerun[shared-stopped]",
        ),
    ),
    "reopen": (
        (
            "installed_pytest",
            "integration/test_lifecycle_recovery.py::test_evidence_only_rerun",
        ),
        (
            "installed_pytest",
            "integration/test_c61.py::test_evidence_only_rerun[local-rerun]",
        ),
        (
            "installed_pytest",
            "integration/test_c61.py::test_evidence_only_rerun[shared-stopped]",
        ),
    ),
    "expand": (
        (
            "domain_fixture",
            "unit/test_c30_workflow.py::test_expansion_gap_and_production_finalizer_registration",
        ),
    ),
    "trip decide": (
        ("in_process_cli", "unit/test_c31_workflow.py::test_trip_precedence"),
        (
            "domain_fixture",
            "unit/test_trip_policy_authority.py::test_trip_decision_requires_own_stopped_generation_pinned_analysis_and_explicit_scope[unlinked "
            "issue preserved-None]",
        ),
        (
            "domain_fixture",
            "unit/test_trip_policy_authority.py::test_expansion_stop_disposition_preserves_exact_reciprocal_links_and_workflow[continue]",
        ),
        (
            "domain_fixture",
            "unit/test_trip_policy_authority.py::test_expansion_stop_disposition_preserves_exact_reciprocal_links_and_workflow[open "
            "child]",
        ),
        (
            "domain_fixture",
            "unit/test_trip_policy_authority.py::test_expansion_stop_disposition_preserves_exact_reciprocal_links_and_workflow[terminal "
            "child]",
        ),
    ),
    "pivot": (
        (
            "domain_fixture",
            "unit/test_c31.py::test_human_pivot_requires_interactive_authority_and_records_separate_reason",
        ),
    ),
    "migrate v0": (
        (
            "installed_pytest",
            "integration/test_c46.py::test_installed_dry_run_preserves_repository",
        ),
        ("installed_pytest", "integration/test_c47.py::test_adoption_identity"),
        ("installed_pytest", "integration/test_c48.py::test_cutover_cas"),
        (
            "installed_pytest",
            "integration/test_v0_cutover.py::test_cutover_fresh_clone",
        ),
    ),
    "decompose reconcile": (
        (
            "in_process_cli",
            "unit/test_c75_workflow.py::test_reconcile_plan_entry_reuses_identity_and_retains_authored_bytes",
        ),
    ),
}

# These coordinates describe the older exact frozen native outcome only. The
# current Prepare row independently requires the current named positive tests.
HISTORICAL_WITNESS_REFERENCES = {
    "test-prepare-warm-offline": {
        "source_commit": "8502fb00c4af5f23207ec7f341d458917b8a139f",
        "artifact": "1090-implementation/run-thxw8eq2/commands.jsonl",
        "positive": "warm --offline completed with exact environment and inventory",
        "separate_negative": "cold --offline unavailable without an installer cache",
    },
}

# Accepted future owners are informational. Keep these selectors out of the
# present positive witness score and exact current collection requirement.
FUTURE_CLI_WITNESSES: dict[str, tuple[str, ...]] = {
    "Gate C C50/#60 with C64/#58": (
        "integration/test_shared_store.py::test_disjoint_sync_replays_after_stale_lease",
        "integration/test_shared_store.py::test_conflicting_inputs",
        "integration/test_shared_store.py::test_publication_recovery",
    ),
    "Gate C C65/#61": (
        "integration/test_execution_races.py::test_expansion_completion_fence",
        "integration/test_execution_races.py::test_shared_stop_no_test_launch",
        "integration/test_execution_races.py::test_trip_before_sync_and_pass",
        "integration/test_execution_races.py::test_reservation_and_review_rebuild",
    ),
    "Gate C C66/#62": (
        "integration/test_delivery_races.py::test_local_delivery_admission",
        "integration/test_delivery_races.py::test_delivery_crash_reconcile",
        "integration/test_delivery_races.py::test_delivery_checkout_race",
    ),
    "Gate C C70/#59": (
        "integration/test_preflight_consumers.py::test_reconcile_with_real_preflight",
        "integration/test_preflight_consumers.py::test_provisional_attempt_with_real_preflight",
        "integration/test_preflight_consumers.py::test_expand_with_real_preflight",
    ),
    "Gate D C52/#68": ("performance/test_budgets.py",),
    "Gate D C59/#69": (
        "packaging/test_wheel.py::test_installed_matrix",
        "platform/test_c36.py",
        "platform/test_c37.py",
    ),
    "Gate D C53/#70": ("packaging/test_release_workflow.py",),
    "Gate D C69/#71": ("packaging/test_release_checker.py",),
    "Gate D C60/#72": ("packaging/test_published_release.py",),
}


def _collect_cli_witnesses(repository_root: Path) -> set[str]:
    """Return package-test-relative pytest node IDs without executing any test."""
    package = (repository_root / "packages" / "aitm-core").resolve()
    tests = package / "tests"
    environment = {
        **os.environ,
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        "PYTEST_ADDOPTS": "",
        "PYTHONDONTWRITEBYTECODE": "1",
        # The package test helpers come from this checkout. Product imports
        # come from the non-editable wheel of the invoking Python environment.
        "PYTHONPATH": str(package),
    }
    collection = subprocess.run(
        (
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "--color=no",
            "-p",
            "no:cacheprovider",
            "-c",
            "pyproject.toml",
            "tests",
        ),
        cwd=package,
        env=environment,
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )
    if collection.returncode:
        raise AssertionError(
            f"Core witness collection exited {collection.returncode}.\n"
            f"{collection.stdout}\n{collection.stderr}"
        )
    selectors = set()
    for line in collection.stdout.splitlines():
        name, separator, node = line.partition("::")
        if not separator or not node or not name.endswith(".py"):
            continue
        path = (package / name).resolve()
        if path.is_relative_to(tests):
            selectors.add(f"{path.relative_to(tests).as_posix()}::{node}")
    if not selectors:
        raise AssertionError(
            "Core witness collection produced no package test selectors."
        )
    return selectors


_SURFACE_SENTINEL = "--aitm-c67-unrecognized-fixture-option"
_SURFACE_SCHEMA = "aitm.command-result/v1"
_SURFACE_REPOSITORY_ERROR = (
    "git rev-parse failed: fatal: not a git repository "
    "(or any of the parent directories): .git"
)
_SURFACE_ALIAS_FORMS = {
    "promote": ("--target", "--to"),
    "demote": ("--target", "--to"),
    "duplicate": ("--replacement", "--of"),
}


class _SurfaceParserCaptured(BaseException):
    """Stop the adapter at the parse boundary before invoking its workflow."""


def _surface_parser_actions(handle, route):
    actions = ()

    def capture(parser, *_args, **_kwargs):
        nonlocal actions
        actions = tuple(tuple(action.option_strings) for action in parser._actions)
        raise _SurfaceParserCaptured

    with (
        patch.object(argparse.ArgumentParser, "parse_args", capture),
        patch.object(argparse.ArgumentParser, "parse_known_args", capture),
    ):
        try:
            handle(route, (_SURFACE_SENTINEL,))
        except _SurfaceParserCaptured:
            pass
    return actions


def _surface_command(executable, root, *argv, import_trace=None):
    environment = {
        name: value
        for name, value in os.environ.items()
        if not name.startswith(("GIT_", "PYTHON"))
    }
    environment.update(
        {
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_CEILING_DIRECTORIES": str(root.resolve()),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "LC_ALL": "C",
            "NO_COLOR": "1",
            "PYTHONNOUSERSITE": "1",
            "TERM": "dumb",
            "TYPER_USE_RICH": "0",
        }
    )
    if import_trace is not None:
        environment["PYTHONPATH"] = str(import_trace.parent)
        environment["AITM_TEST_IMPORT_TRACE"] = str(import_trace)
    with TemporaryDirectory(prefix="cli-probe-", dir=root) as directory:
        result = subprocess.run(
            (str(executable), *argv),
            cwd=directory,
            env=environment,
            text=True,
            capture_output=True,
            timeout=30,
            check=False,
        )
        files = tuple(sorted(path.name for path in Path(directory).iterdir()))
    return result, files


def _surface_audit_help(executable, root, required, actual_adapters):
    expected_roots = {route.split()[0] for route in required}
    groups = {}
    for route in required:
        prefix, separator, child = route.partition(" ")
        if separator:
            groups.setdefault(prefix, set()).add(child)

    observer = root / "observer"
    observer.mkdir()
    (observer / "sitecustomize.py").write_text(
        "import atexit\n"
        "import os\n"
        "import sys\n"
        "@atexit.register\n"
        "def record_loaded_modules():\n"
        "    with open(os.environ['AITM_TEST_IMPORT_TRACE'], 'w') as trace:\n"
        "        trace.write('\\n'.join(sorted(sys.modules)))\n"
    )
    mismatches = []
    control = observer / "eager-adapter-control.txt"
    control_adapter = "aitm_core.cli.lifecycle"
    eager, files = _surface_command(
        Path(sys.executable),
        root,
        "-c",
        "from importlib import import_module; import_module('aitm_core.cli.lifecycle')",
        import_trace=control,
    )
    if (
        eager.returncode
        or eager.stderr
        or files
        or not control.is_file()
        or control_adapter not in control.read_text().splitlines()
    ):
        mismatches.append("Help import observer missed the dynamic adapter control")

    for argv in [(), *((prefix,) for prefix in sorted(groups))]:
        label = " ".join(argv) or "root"
        trace = observer / f"{label}.txt"
        help_result, files = _surface_command(
            executable, root, *argv, "--help", import_trace=trace
        )
        imported = set(trace.read_text().splitlines()) if trace.is_file() else set()
        diagnostics = help_result.stderr
        if (
            help_result.returncode
            or files
            or diagnostics
            or "aitm_core.cli.app" not in imported
        ):
            mismatches.append(
                f"{label}: help failed in the installed entry point "
                f"(exit={help_result.returncode}, files={files!r}, stderr={diagnostics!r})"
            )
        if loaded := sorted(imported & actual_adapters):
            mismatches.append(f"{label}: help imported route adapters {loaded!r}")

        if argv:
            match = re.search(r"Subcommands: ([^.]+)\.", help_result.stdout)
            children = match[1].split(", ") if match else []
            if sorted(children) != sorted(groups[label]):
                mismatches.append(f"{label}: group help subcommands {children!r}")
        else:
            options, _, commands = help_result.stdout.partition("\nCommands:\n")
            visible = [
                line.split()[0] for line in commands.splitlines() if line.strip()
            ]
            if sorted(visible) != sorted(expected_roots):
                mismatches.append(f"root: help commands {visible!r}")
            if not re.search(r"^\s+--json(?:\s|$)", options, re.M):
                mismatches.append("root: help lacks --json")
    return mismatches


def _surface_invalid_result(executable, root, argv, expected, mismatches, label):
    result, files = _surface_command(executable, root, "--json", *argv)
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    observed = {
        "exit": result.returncode,
        "schema": payload.get("schema"),
        "local": payload.get("local"),
        "evidence": payload.get("evidence"),
    }
    exact = {
        **expected,
        "schema": _SURFACE_SCHEMA,
        "evidence": [expected["evidence"]],
    }
    if observed != exact or result.stderr or files:
        mismatches.append(
            f"{label}: expected {exact!r}, got {observed!r} "
            f"(stderr={result.stderr!r}, files={files!r})"
        )
    return observed


_LOCAL_PATHS = frozenset(("local inspect", "local check", "local verify"))

_C87_MANAGED_PATHS = frozenset(
    (
        "managed",
        "managed backfill",
        "managed catalog",
        "managed create",
        "managed pickup",
        "managed reconcile",
        "managed retire",
        "managed pr-push",
        "managed pr-refresh-source",
        "managed pr-refresh-target",
        "managed pr-ready",
        "managed pr-retarget",
        "managed pr-merge",
        "managed pr-reconcile",
        "managed pr-observe",
    )
)


def _inspect_cli_surface(root, required):
    """Audit the installed catalog, help, parsers and isolated CLI controls."""
    root.mkdir()
    observations = {}
    mismatches = []
    executable = Path(sys.executable).with_name("aitm")
    installed_catalog = Path(
        distribution("aitm-core").locate_file("aitm_core/cli/catalog.py")
    )
    if (
        not executable.is_file()
        or installed_catalog.resolve() != Path(catalog.__file__).resolve()
    ):
        return observations, (
            "Run the audit with a non-editable installed Core wheel.",
        )

    actual = {" ".join(path): adapter for path, adapter in catalog.ROUTES.items()}
    if len(required) != 60:
        mismatches.append(f"Expected 60 independent routes, received {len(required)}")

    # C87 uses a separate versioned command/result contract. Keep every
    # original C67 parser probe and also audit the additive installed help.
    for route in sorted(_LOCAL_PATHS):
        if actual.get(route) != "aitm_core.cli.local_checks":
            mismatches.append(f"Missing local route: {route}")
        _surface_invalid_result(
            executable,
            root,
            (*route.split(), "2"),
            {
                "exit": 5,
                "local": "unavailable",
                "evidence": "local advisory unavailable",
            },
            mismatches,
            route,
        )
    for route in sorted(_C87_MANAGED_PATHS):
        if actual.get(route) != "aitm_core.cli.managed_lifecycle":
            mismatches.append(f"Missing C87 managed route: {route}")
    mismatches.extend(
        _surface_audit_help(
            executable,
            root,
            (*required, *_C87_MANAGED_PATHS, *_LOCAL_PATHS),
            set(actual.values()),
        )
    )
    unknown, files = _surface_command(
        executable, root, "--json", "no-such-c67-route", _SURFACE_SENTINEL
    )
    if (
        unknown.returncode != 2
        or unknown.stdout.strip()
        or "No such command 'no-such-c67-route'." not in unknown.stderr
        or files
    ):
        mismatches.append(
            f"Unregistered command did not fail as expected: {unknown!r}, {files!r}"
        )

    observations.update(
        (route, {"adapter": adapter, "options": ()})
        for route, adapter in actual.items()
        if route not in required
        and route not in _C87_MANAGED_PATHS
        and route not in _LOCAL_PATHS
    )
    for route, expectation in required.items():
        path = tuple(route.split())
        adapter = actual.get(route)
        if adapter is None:
            continue
        actions = ()
        try:
            handler = getattr(import_module(adapter), "handle", None)
        except ImportError as error:
            mismatches.append(f"{route}: cannot import {adapter}: {error}")
        else:
            if callable(handler):
                actions = _surface_parser_actions(handler, path)
            else:
                mismatches.append(f"{route}: {adapter} lacks a callable handler")
        options = tuple(
            sorted(
                option
                for action in actions
                for option in action
                if option.startswith("--")
            )
        )
        row = observations[route] = {
            "adapter": adapter,
            "options": options,
            "invalid": _surface_invalid_result(
                executable,
                root,
                (*path, _SURFACE_SENTINEL),
                expectation["invalid"],
                mismatches,
                route,
            ),
        }
        if route == "supersede" and (
            ("--replacement",) not in actions or "--of" in options
        ):
            mismatches.append("supersede: expected --replacement without --of")
        if route in _SURFACE_ALIAS_FORMS:
            forms = _SURFACE_ALIAS_FORMS[route]
            if not any(set(forms) <= set(action) for action in actions):
                mismatches.append(
                    f"{route}: {forms!r} must bind the same parser action"
                )
            row["aliases"] = {}
            for form in forms:
                argv = (
                    *path,
                    "1",
                    "--binding",
                    "fixture",
                    "--generation",
                    "1",
                    "--session",
                    "fixture",
                    form,
                    "2" if route == "duplicate" else "plan",
                    "--reason",
                    "Preserve input",
                )
                row["aliases"][form] = _surface_invalid_result(
                    executable,
                    root,
                    argv,
                    {
                        "exit": 3,
                        "local": "integrity-error",
                        "evidence": _SURFACE_REPOSITORY_ERROR,
                    },
                    mismatches,
                    f"{route} {form}",
                )

    return observations, tuple(mismatches)


def _positive_coordinates(snapshot):
    return [snapshot.revision, snapshot.tree]


def _positive_receipt(repo, result, **readback):
    assert result["schema"] == "aitm.command-result/v1"
    assert result["local"] == "completed" and result["operation_id"], result
    snapshot = repo.tip()
    return {
        "code": git(repo.root, "rev-parse", "HEAD", "HEAD^{tree}").splitlines(),
        "planning": snapshot.revision,
        "tree": snapshot.tree,
        "operation": result["operation_id"],
        "command": result,
        **readback,
    }


def _tty_init(root, policy_inputs):
    _root(root)
    # The real C28 profile also supplies #1113's original terminal state.
    workflow = root.parent / "tty-workflow.toml"
    workflow.write_bytes(PROFILE)
    init = (
        "init",
        "--local",
        "--default-branch",
        "trunk",
        "--review-policy",
        policy_inputs[1],
        "--workflow",
        str(workflow),
    )
    primary, secondary = openpty()
    try:
        with Popen(
            (EXECUTABLE, "--json", *init),
            cwd=root,
            stdin=secondary,
            stdout=PIPE,
            stderr=PIPE,
        ) as process:
            write(primary, b"cli-audit-planning\n")
            try:
                output, prompt = process.communicate(timeout=20)
            except TimeoutExpired:
                process.kill()
                process.communicate()
                raise
        proposal = loads(output)
        assert b"Planning branch [planning]:" in prompt, prompt
        assert (process.returncode, proposal["local"], proposal["publication"]) == (
            4,
            "completed",
            "pending",
        ), proposal
    finally:
        close(primary)
        close(secondary)

    git(root, "add", ".aitm.toml", "aitm-workflow.toml", ".gitignore")
    git(root, "commit", "-qm", "Commit exact native proposal")
    adopted = completed(root, *init)
    assert adopted["publication"] == "not-applicable"
    assert adopted["operation_id"] == proposal["operation_id"]
    planning_ref = "refs/heads/cli-audit-planning"
    installation, _ = _active_installation(Repository(root, planning_ref))
    repo = installation.repository
    assert installation.store.planning_ref == planning_ref
    assert _positive_coordinates(repo.tip()) == [
        git(root, "rev-parse", ref) for ref in (planning_ref, planning_ref + "^{tree}")
    ]
    return installation, _positive_receipt(
        repo,
        adopted,
        proposal=proposal,
        prompt=prompt.decode(),
        planning_ref=planning_ref,
    )


def _positive_entity(repo, result, title, kind):
    entity = result["entity"]
    raw = repo.read_blobs(repo.tip().tree, (entity["document"],))[entity["document"]]
    assert raw is not None
    metadata = loads(raw.splitlines()[1])
    assert metadata["identity"] == entity["identity"]
    assert metadata["event"] == f"core.{kind}.created"
    assert metadata["title"] == title
    return entity


def _positive_draft(repo, flags, title):
    result = completed(repo.root, "draft", "new", title, *flags)
    return _positive_entity(repo, result, title, "draft")


def _positive_graduate(repo, draft, kind, number, *extra):
    original_path = draft["document"]
    original = repo.read_blobs(repo.tip().tree, (original_path,))[original_path]
    result = completed(
        repo.root,
        "graduate",
        "--draft",
        draft["identity"],
        "--kind",
        kind,
        "--target",
        "refs/heads/trunk",
        *extra,
    )
    assert result["issue"] == number, result
    snapshot = repo.tip()
    life = read_graph(repo, snapshot).stories[number]
    assert (life.kind, life.graduation.source_id) == (kind, draft["identity"])
    new_path = str(Path(story_event_path(number)).with_name("draft.md"))
    assert (
        original and repo.read_blobs(snapshot.tree, (new_path,))[new_path] == original
    )
    return result


def _positive_terminal(
    repo, action, source, replacement, reason, expected, state, *flags
):
    source_path = story_event_path(source)
    path = str(Path(source_path).parent / "design/current.md")
    bound = completed(
        repo.root, "bind", source, "--session", "surface-author", "--path", path
    )
    holder = Binding.model_validate_json(bound["evidence"][0])
    before = repo.tip()
    replacement_path = story_event_path(1 if action == "abandon" else replacement)
    previous = repo.read_blobs(before.tree, (source_path, replacement_path))
    result = completed(
        repo.root, action, source, *flags, "--reason", reason, *_coords(holder)
    )
    after = repo.tip()
    raw = repo.read_blobs(after.tree, (source_path, replacement_path))
    assert after != before and raw[source_path] != previous[source_path]
    assert raw[replacement_path] and raw[replacement_path] == previous[replacement_path]
    assert raw[source_path].startswith(previous[source_path])
    life = fold(raw[source_path].splitlines(keepends=True), core_reducers()).domains[
        "lifecycle"
    ]
    assert life.story_id == source
    event = life.transitions[-1]
    assert (event.disposition, event.replacement_story, event.reason) == (
        expected,
        replacement,
        reason,
    )
    assert life.workflow_state.terminal and life.workflow_state.state_id == state
    return _positive_receipt(
        repo,
        result,
        previous=_positive_coordinates(before),
        story=life.story_id,
        replacement_story=event.replacement_story,
        disposition=event.disposition,
        reason=event.reason,
        terminal=life.workflow_state.terminal,
        state=life.workflow_state.state_id,
        journal_sha256=sha256(raw[source_path]).hexdigest(),
        replacement_journal_sha256=sha256(raw[replacement_path]).hexdigest(),
    )


def _positive_duplicate(installation, scratch):
    repo = installation.repository
    anchor = scratch / "duplicate-anchor.json"
    anchor.write_text(installation.store.model_dump_json())
    flags = (
        "--anchor",
        anchor,
        "--installation",
        state_directory(repo) / "installation.json",
    )
    for number, title in enumerate(
        ("Documented duplicate", "Existing replacement", "Legacy duplicate"), start=1
    ):
        _positive_graduate(repo, _positive_draft(repo, flags, title), "story", number)
    reason = "Already covered"
    documented = _positive_terminal(
        repo, "duplicate", 1, 2, reason, "duplicate", "closed", "--of", 2
    )
    legacy = _positive_terminal(
        repo, "duplicate", 3, 2, reason, "duplicate", "closed", "--replacement", 2
    )
    assert (
        documented["replacement_journal_sha256"] == legacy["replacement_journal_sha256"]
    )
    return {"--of": documented, "--replacement": legacy}


def _positive_intake(walk):
    repo = walk.repo
    flags = walk.read_flags
    title = "CLI audit intake"
    added = walk.command("idea", "add", title, *flags)
    idea = _positive_entity(repo, added, title, "idea")
    add_receipt = _positive_receipt(repo, added, entity=idea, title=title)

    snapshot = repo.tip()
    listed = walk.command("idea", "list", *flags)
    assert [entity for entity in listed["entities"] if entity == idea] == [idea]
    assert repo.tip() == snapshot
    list_receipt = _positive_receipt(repo, listed, entity=idea)

    opened = walk.command(
        "idea", "open", idea["identity"], "--session", "surface-idea", *flags
    )
    assert opened["entity"] == idea and repo.tip() == snapshot
    holder = Binding.model_validate_json(opened["evidence"][0])
    scope = EntityRef.model_validate(idea)
    assert holder.scope == scope and holder.active and holder.session == "surface-idea"
    assert (holder.planning.commit, holder.planning.tree) == (
        snapshot.revision,
        snapshot.tree,
    )
    assert holder.identity == opened["operation_id"]
    assert Workspace(walk.installation).lookup(scope) == holder
    open_receipt = _positive_receipt(
        repo, opened, entity=idea, binding=holder.model_dump(mode="json")
    )
    return {
        "idea-add": add_receipt,
        "idea-list": list_receipt,
        "idea-open": open_receipt,
    }


def _positive_readback(walk):
    repo = walk.repo
    expected = [(1, "Verify the local workflow"), (2, "Story 2"), (3, "Story 3")]
    receipts = {}
    for case, route in (
        ("list-refresh", ("list", "--refresh")),
        ("index-rebuild", ("index", "rebuild")),
    ):
        snapshot = repo.tip()
        result = walk.command(*route, *walk.read_flags)
        if case == "index-rebuild":
            assert (
                "Rebuilt the index for the pinned planning tree." in result["evidence"]
            )
        observed = result["read"]
        selected = [observed["commit"], observed["tree"]]
        assert selected == _positive_coordinates(snapshot) and repo.tip() == snapshot
        assert observed["shared_freshness"] == "local-only"
        rows = observed["rows"]
        if case == "index-rebuild":
            rows = [row for row in rows if row["kind"] == "story"]
        assert sorted((row["story_id"], row["title"]) for row in rows) == expected
        receipts[case] = _positive_receipt(
            repo,
            result,
            selected=selected,
            stories=sorted(row["story_id"] for row in rows),
        )
    return receipts


def _qualify_cli_workflows(root, monkeypatch, policy_inputs):
    """Exercise live local writes and independent installed readbacks."""
    root.mkdir(exist_ok=True)
    with monkeypatch.context() as isolated:
        _isolated_git(isolated)
        installation, init = _tty_init(root / "tty", policy_inputs)
        local = root / "local"
        local.mkdir()
        walk = LocalWalk(FixturePolicy("default", Path(policy_inputs[1])), local)
        assert walk.story == 1
        repo = walk.repo
        receipts = {"init-tty": init, **_positive_intake(walk)}

        epic_draft = _positive_draft(repo, walk.read_flags, "epic draft")
        child_draft = _positive_draft(repo, walk.read_flags, "child draft")
        snapshot = repo.tip()
        drafts = walk.command("draft", "list", *walk.read_flags)
        assert sorted(
            drafts["entities"], key=lambda entity: entity["identity"]
        ) == sorted([epic_draft, child_draft], key=lambda entity: entity["identity"])
        assert repo.tip() == snapshot
        receipts["draft-list"] = _positive_receipt(
            repo, drafts, entities=[epic_draft, child_draft]
        )
        _positive_graduate(repo, epic_draft, "epic", 2)
        graduated = _positive_graduate(repo, child_draft, "story", 3, "--parent", 2)
        graph = read_graph(repo, repo.tip()).stories
        assert graph[3].relationships.parent == 2
        assert graph[2].relationships.children == (3,)
        receipts["graduate-parent"] = _positive_receipt(
            repo, graduated, child=3, parent=2, parent_children=[3]
        )

        linked = walk.command("link", 3, "--blocked-by", 1)
        graph = read_graph(repo, repo.tip()).stories
        assert graph[3].relationships.blocked_by == (1,)
        assert graph[1].relationships.blocking == (3,)
        receipts["link"] = _positive_receipt(
            repo, linked, story=3, blocker=1, blocking=[3]
        )
        receipts.update(_positive_readback(walk))

        _positive_graduate(
            repo, _positive_draft(repo, walk.read_flags, "abandon draft"), "story", 4
        )
        reason = "Retire the disposable story"
        receipts["supersede"] = _positive_terminal(
            repo, "supersede", 3, 1, reason, "superseded", "done", "--replacement", 1
        )
        receipts["abandon"] = _positive_terminal(
            repo, "abandon", 4, None, reason, "abandoned", "done"
        )
        assert (
            receipts["supersede"]["replacement_journal_sha256"]
            == receipts["abandon"]["replacement_journal_sha256"]
        )
        receipts["duplicate"] = _positive_duplicate(installation, root)
        return receipts


def _route_expectations(declarations):
    expectations = {}
    for name, expected in declarations:
        if name in expectations:
            raise ValueError(f"Duplicate route declaration: {name}")
        expectations[name] = expected
    return expectations


@dataclass(frozen=True)
class SurfaceRequirements:
    root: Path
    environment: pytest.MonkeyPatch
    policy_inputs: tuple
    routes: tuple[tuple[str, dict], ...]


@dataclass(frozen=True)
class RouteCoverageReport:
    routes: dict
    native_receipts: dict
    pivot_agent_refusal: dict
    historical_witnesses: dict
    future_witnesses: dict[str, tuple[str, ...]]
    mismatches: tuple[str, ...]


def _pivot_agent_refusal(root, environment, policy_inputs):
    root.mkdir()
    with environment.context() as isolated:
        case = accept_provisional_plan(root, isolated, policy_inputs)
        child_environment = os.environ.copy()
        child_environment["CODEX_THREAD_ID"] = (
            child_environment.get("CODEX_THREAD_ID")
            or "known-agent-qualification-fixture"
        )
        planning = case.repo.tip()
        journal = story_event_path(case.story)
        raw = case.repo.read_blobs(planning.tree, (journal,))[journal]
        attempt = current_attempt(fold(raw.splitlines(keepends=True), core_reducers()))
        assert attempt is not None and attempt.clock_mode == "active"
        refs = git(case.root, "for-each-ref", "--format=%(refname) %(objectname)")
        arguments = [
            str(Path(executable).with_name("aitm")),
            "--json",
            "pivot",
            str(case.story),
            "--reason",
            "Fixture agent requests pivot",
            "--scope-change",
            "Check interactive custody boundary",
        ]
        master, slave = pty.openpty()
        try:
            assert os.isatty(slave)
            with Popen(
                arguments,
                cwd=case.root,
                env=child_environment,
                stdin=slave,
                stdout=slave,
                stderr=PIPE,
            ) as process:
                try:
                    _, error = process.communicate(timeout=30)
                except TimeoutExpired:
                    process.kill()
                    process.communicate()
                    raise
                status = process.returncode
            os.set_blocking(master, False)
            output = os.read(master, 8192)
        finally:
            os.close(slave)
            os.close(master)
        result = json.loads(output)
        assert (status, result["local"]) == (1, "refused"), (result, error)
        assert result["evidence"] == [
            "Pivot requires a cooperative interactive human request."
        ]
        assert case.repo.tip() == planning
        assert case.repo.read_blobs(planning.tree, (journal,))[journal] == raw
        assert (
            git(case.root, "for-each-ref", "--format=%(refname) %(objectname)") == refs
        )
        return {
            "story": case.story,
            "exit": status,
            "local": result["local"],
            "evidence": result["evidence"],
            "operation": result["operation_id"],
            "planning_commit": planning.revision,
            "planning_tree": planning.tree,
            "journal_sha256": sha256(raw).hexdigest(),
            "refs": refs.splitlines(),
        }


def _join_witnesses(required, witnesses, receipts, collected):
    verified = {}
    mismatches = []
    for route in required:
        current = []
        for kind, locator in witnesses.get(route, ()):
            if kind == "disposable_installed_receipt":
                if locator not in receipts:
                    mismatches.append(f"{route}: missing installed receipt {locator}")
                    continue
            elif kind == "historical_installed_receipt":
                # Retain historical proof separately from the current positive score.
                continue
            elif kind not in PYTEST_WITNESS_KINDS or locator not in collected:
                mismatches.append(f"{route}: missing collected witness {locator}")
                continue
            current.append(
                {
                    "kind": kind,
                    "locator": locator,
                    "owner": (
                        "integration/test_cli_surface.py"
                        if kind == "disposable_installed_receipt"
                        else locator.split("::", 1)[0]
                    ),
                    "status": "observed"
                    if kind == "disposable_installed_receipt"
                    else "located",
                }
            )
        if not current:
            mismatches.append(f"{route}: no positive witness")
        verified[route] = current
    return verified, tuple(mismatches)


def _compare_installed_inventory(required, observations):
    mismatches = [
        *(
            f"missing installed route: {name}"
            for name in sorted(required.keys() - observations.keys())
        ),
        *(
            f"unmapped installed route: {name}"
            for name in sorted(observations.keys() - required.keys())
        ),
    ]
    for route in sorted(required.keys() & observations.keys()):
        missing = set(required[route]["options"]) - set(observations[route]["options"])
        mismatches.extend(
            f"{route}: missing option {option}" for option in sorted(missing)
        )
    return tuple(mismatches)


def audit_cli_surface(required_routes: SurfaceRequirements) -> RouteCoverageReport:
    """Audit fixed installed routes with independently declared expectations."""
    root = required_routes.root
    environment = required_routes.environment
    options = _route_expectations(required_routes.routes)
    with environment.context() as isolated:
        isolated.setenv("GIT_CONFIG_NOSYSTEM", "1")
        isolated.setenv("GIT_CONFIG_GLOBAL", os.devnull)
        isolated.setenv("GIT_ALLOW_PROTOCOL", "file")
        observed, installed_mismatches = _inspect_cli_surface(root / "parser", options)
        receipts = _qualify_cli_workflows(
            root / "native", isolated, required_routes.policy_inputs
        )
    pivot = _pivot_agent_refusal(
        root / "pivot", environment, required_routes.policy_inputs
    )
    collected = _collect_cli_witnesses(Path(__file__).resolve().parents[4])
    proofs, witness_mismatches = _join_witnesses(
        options, POSITIVE_WITNESSES, receipts, collected
    )
    rows = {
        name: {
            **row,
            "required_options": options[name]["options"],
            "required_invalid": options[name]["invalid"],
            "positive_witnesses": proofs[name],
        }
        for name, row in observed.items()
        if name in options
    }
    return RouteCoverageReport(
        rows,
        receipts,
        pivot,
        HISTORICAL_WITNESS_REFERENCES,
        FUTURE_CLI_WITNESSES,
        (
            *installed_mismatches,
            *_compare_installed_inventory(options, observed),
            *witness_mismatches,
        ),
    )


def test_cli_surface(tmp_path, monkeypatch, policy_inputs):
    report = audit_cli_surface(
        SurfaceRequirements(tmp_path, monkeypatch, policy_inputs, REQUIRED_ROUTES)
    )
    assert not report.mismatches, "\n".join(report.mismatches)
    assert len(report.routes) == 60

    repeated = (*REQUIRED_ROUTES, REQUIRED_ROUTES[0])
    with pytest.raises(ValueError, match="Duplicate route declaration: init"):
        audit_cli_surface(
            SurfaceRequirements(tmp_path, monkeypatch, policy_inputs, repeated)
        )

    required = _route_expectations(REQUIRED_ROUTES)
    missing = dict(report.routes)
    del missing["show"]
    assert "missing installed route: show" in _compare_installed_inventory(
        required, missing
    )
    extra = {**report.routes, "unmapped": report.routes["show"]}
    assert "unmapped installed route: unmapped" in _compare_installed_inventory(
        required, extra
    )
    promote = report.routes["promote"]
    without_legacy = {
        **report.routes,
        "promote": {
            **promote,
            "options": [
                option for option in promote["options"] if option != "--target"
            ],
        },
    }
    assert "promote: missing option --target" in _compare_installed_inventory(
        required, without_legacy
    )
    _, without_witness = _join_witnesses(
        {"duplicate": required["duplicate"]}, {}, report.native_receipts, set()
    )
    assert without_witness == ("duplicate: no positive witness",)

    (tmp_path / "cli-surface-proof.json").write_text(
        json.dumps(asdict(report), default=str, indent=2) + "\n"
    )
