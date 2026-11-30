"""Exercise source evidence at a tiny Git repository boundary."""

from pathlib import Path

from aitm_core.machine import source_guards
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.store.objects import Repository
from tests.integration.test_c08 import git


def source(repo: Repository, ref: str = "HEAD") -> SourceSnapshot:
    revision = repo._git("rev-parse", "--verify", ref).strip().decode("ascii")
    tree = repo.read_tree(revision)
    return SourceSnapshot(commit=revision, tree=tree.tree)


def commit(root: Path, value: str, subject: str) -> None:
    (root / "code").write_text(value)
    git(root, "add", "code")
    git(root, "commit", "-qm", subject)


def test_git_observation_requires_exact_bound_lineage_and_tagged_delta(tmp_path):
    git(tmp_path, "init", "-q", "-b", "work")
    git(tmp_path, "config", "user.name", "Fixture")
    git(tmp_path, "config", "user.email", "fixture@example.invalid")
    repo = Repository(tmp_path, "refs/heads/work")
    commit(tmp_path, "base", "[#16] Earlier")
    baseline = source(repo)

    def observe(candidate, branch=repo.ref):
        return source_guards.capture_source_commits(
            repo, branch, story=16, baseline=baseline, candidate=candidate
        )

    assert observe(baseline).code == "candidate-source-empty"
    git(tmp_path, "commit", "--allow-empty", "-qm", "[#16] Empty")
    commit(tmp_path, "unrelated delta", "[#160] Other story")
    before_merge = source(repo)
    assert observe(before_merge).code == "candidate-source-tag-missing"

    git(tmp_path, "switch", "-qc", "side")
    commit(tmp_path, "side change", "[#16] Side")
    side = source(repo)
    assert observe(side).code == "candidate-source-stale"
    git(tmp_path, "switch", "-q", "work")
    git(tmp_path, "merge", "--no-ff", "-qm", "[#16] Merge only", "side")
    assert observe(source(repo)).code == "candidate-source-tag-missing"

    commit(tmp_path, "story change", "[#16] Implement")
    tagged = source(repo)
    commit(tmp_path, "final change", "Follow-up")
    candidate = source(repo)
    result = observe(candidate)
    assert result.status == "pass"
    assert result.source_commits.baseline == baseline
    assert result.source_commits.candidate == candidate
    assert result.source_commits.commits == (tagged.commit,)

    assert observe(candidate.model_copy(update={"tree": baseline.tree})).code == (
        "candidate-source-stale"
    )
    assert observe(tagged).code == "candidate-source-stale"
    git(tmp_path, "switch", "--orphan", "foreign")
    commit(tmp_path, "foreign content", "[#16] Foreign")
    assert (
        observe(source(repo), "refs/heads/foreign").code == "candidate-source-lineage"
    )
