"""Expected-old ref updates for workflow tests without a Git process."""

from aitm_core.store.objects import GitCommandError


class MemoryRefs:
    def __init__(self, refs):
        self.refs = dict(refs)
        self.updates = 0

    def compare_and_swap(self, ref, revision, expected):
        current = self.refs.get(ref)
        if current is None and expected != "0" * 40:
            raise GitCommandError("rev-parse", b"missing ref")
        if (current or "0" * 40) != expected:
            return False
        self.refs[ref] = revision
        self.updates += 1
        return True
