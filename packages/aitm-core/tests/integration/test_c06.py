"""Exercise the clone-common advisory filesystem lock across two threads."""

from concurrent.futures import ThreadPoolExecutor
from threading import Event

from aitm_core.store.gate import RefIdentity, RefMutationKind, ref_gate
from tests.support.pickup import no_processes as no_processes
from tests.support.store_git_facts import REF
from tests.support.store_git_facts import git_facts as git_facts
from tests.support.store_git_facts import store as store


def test_clone_lock_serializes_distinct_ref_purposes(store, git_facts):
    repo, _ = store
    entered = Event()
    alternate = "refs/heads/candidate"
    git_facts.repositories[repo.root].refs[alternate] = repo.tip().revision

    def other_target():
        with ref_gate(repo, RefIdentity(alternate), RefMutationKind.DELIVERY):
            entered.set()

    with ThreadPoolExecutor(max_workers=1) as worker:
        with ref_gate(repo, RefIdentity(REF), RefMutationKind.PLANNING):
            result = worker.submit(other_target)
            assert not entered.wait(0.1)
        assert entered.wait(5)
        result.result(timeout=5)
