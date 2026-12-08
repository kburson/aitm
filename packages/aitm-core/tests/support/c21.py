"""Git fixture for allocator interleaving and local bootstrap."""

from subprocess import CompletedProcess

from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW
from tests.support.planning_repository import DiscardRepository


class AllocatorRepository(DiscardRepository):
    def __init__(self, root, files, *, workflow=None, local_ref=None):
        super().__init__(root, files)
        self.before_send = None
        self.lose_reply = False
        self.offline = False
        self.pushes = []
        self.bootstrap_requests = []
        if local_ref is None:
            assert workflow is not None
            self.code = self._commit(
                self.code, {WORKFLOW: workflow}, "Graduation policy"
            )
        else:
            self.ref = local_ref
            self.code = self._commit(None, {}, "Code root")
            self.current = None

    @property
    def identity(self):
        return self.genesis.store

    @property
    def root(self):
        return self.directory

    def join_worker(self, directory):
        worker = super().join_worker(directory)
        worker.pushes = []
        return worker

    def _ref(self, name):
        if name == self.ref and self.current is None:
            return None
        return super()._ref(name)

    def _push_response(self, args, data):
        _, _, lease, _, _, update = args
        prefix = f"--force-with-lease={self.ref}:"
        assert lease.startswith(prefix)
        revision, ref = update.split(":", 1)
        assert ref == self.ref
        expected = lease.removeprefix(prefix)
        hook, self.before_send = self.before_send, None
        if hook is not None:
            hook(revision, expected)
        result = super()._run(*args, data=data)
        self.pushes.append((revision, expected, result.returncode == 0))
        if self.lose_reply:
            self.lose_reply = False
            assert result.returncode == 0
            raise OSError("Lost response after accepted push")
        return result

    def _run(self, *args, data=None):
        def ok(stdout=b""):
            return CompletedProcess(args, 0, stdout, b"")

        match args:
            case ("push", "--porcelain", _, "--", _, _):
                return self._push_response(args, data)
            case ("symbolic-ref", "-q", "HEAD"):
                return ok((DEFAULT + "\n").encode())
            case ("rev-parse", "--verify", "HEAD"):
                return ok((self.code.revision + "\n").encode())
            case ("mktree",):
                assert self.ref != PLANNING and self.current is None and data == b""
                self.bootstrap_requests.append((args, data))
                return ok((self.genesis.tree + "\n").encode())
            case ("commit-tree", tree, "-m", "aitm-planning-root: v1"):
                assert (
                    self.current is None and tree == self.genesis.tree and data is None
                )
                self.bootstrap_requests.append((args, data))
                return ok((self.genesis.revision + "\n").encode())
            case ("update-ref", "--stdin") if self.current is None:
                start, option, create, prepare, commit = data.decode().splitlines()
                verb, ref, revision = create.split()
                assert (start, option, verb, ref, prepare, commit) == (
                    "start",
                    "option no-deref",
                    "create",
                    self.ref,
                    "prepare",
                    "commit",
                )
                self.bootstrap_requests.append((args, data))
                self.current = self.read_tree(revision)
                return ok()
            case _:
                return super()._run(*args, data=data)
