"""Seed native Git object and process responses for TIA selection workflows."""

import os
import stat
import subprocess
import sys
from hashlib import sha1
from types import SimpleNamespace

_PROCESS_EVENTS = {
    "subprocess.Popen",
    "os.exec",
    "os.posix_spawn",
    "os.spawn",
    "os.system",
    "os.fork",
    "os.forkpty",
}
_EMPTY = ("000000", "0" * 40)
_DIFF_FLAGS = (
    "--raw",
    "--no-abbrev",
    "-z",
    "--no-ext-diff",
    "--no-textconv",
    "-O/dev/null",
    "--no-relative",
    "--ignore-submodules=none",
    "--find-renames=50%",
    "-l1000",
)
_GIT_FLAGS = (
    "--no-replace-objects",
    "--no-lazy-fetch",
    "--no-optional-locks",
    "-c",
    "core.fsmonitor=false",
    "-c",
    "core.untrackedCache=false",
    "-c",
    "core.ignoreCase=false",
    "-c",
    "core.precomposeUnicode=false",
    "-c",
    "protocol.allow=never",
)


class TiaRepository:
    def __init__(self, root, monkeypatch, *, git_module=None):
        if git_module is None:
            from tia import snapshot as git_module

        self.root = root.resolve()
        metadata = self.root / ".git"
        metadata.mkdir()
        self.empty_path = str(metadata / "empty")
        self.legacy_executable = metadata / "legacy" / "git"
        self.executable = metadata / "current" / "git"
        monkeypatch.setenv(
            "PATH",
            os.pathsep.join(
                (
                    self.empty_path,
                    str(self.legacy_executable.parent),
                    str(self.executable.parent),
                    os.environ.get("PATH", ""),
                )
            ),
        )
        self.head = None
        self.head_ref = b"refs/heads/trunk"
        self.index = {}
        self.objects = {}
        self.trees = {}
        self.commits = {}
        self.renames = {}
        monkeypatch.setattr(git_module, "_run_git", self.run)
        monkeypatch.setattr(git_module, "shutil", SimpleNamespace(which=self.which))

    def which(self, name, *, path):
        assert name == "git"
        if path == self.empty_path:
            return None
        if path == str(self.legacy_executable.parent):
            return str(self.legacy_executable)
        assert path == str(self.executable.parent)
        return str(self.executable)

    def _object(self, kind, raw):
        oid = sha1(f"{kind} {len(raw)}\0".encode() + raw).hexdigest()
        self.objects[oid] = kind, raw
        return oid

    def _files(self):
        return {
            os.fsencode(file.relative_to(self.root)): file
            for file in self.root.rglob("*")
            if file.relative_to(self.root).parts[0] != ".git"
            and (file.is_file() or file.is_symlink())
        }

    def _file_entry(self, file):
        if file.is_symlink():
            return "120000", self._object("blob", os.fsencode(os.readlink(file)))
        mode = "100755" if file.stat().st_mode & stat.S_IXUSR else "100644"
        return mode, self._object("blob", file.read_bytes())

    def _tree_body(self, entries):
        directories = {}
        rows = []
        for path, (mode, oid) in entries.items():
            name, slash, rest = path.partition(b"/")
            if slash:
                directories.setdefault(name, {})[rest] = (mode, oid)
            else:
                rows.append((name, mode, oid))
        rows.extend(
            (name, "40000", self._tree_body(entries))
            for name, entries in directories.items()
        )
        rows.sort(key=lambda row: row[0] + (b"/" if row[1] == "40000" else b""))
        return self._object(
            "tree",
            b"".join(
                mode.encode() + b" " + name + b"\0" + bytes.fromhex(oid)
                for name, mode, oid in rows
            ),
        )

    def write_tree(self):
        oid = self._tree_body(self.index)
        self.trees[oid] = self.index.copy()
        return oid

    def commit_tree(self, tree, parents, message):
        assert tree in self.trees and all(parent in self.commits for parent in parents)
        actor = b"Fixture <fixture@example.test> 1795622400 +0000"
        raw = (
            f"tree {tree}\n".encode()
            + b"".join(f"parent {parent}\n".encode() for parent in parents)
            + b"author "
            + actor
            + b"\ncommitter "
            + actor
            + b"\n\n"
            + message.encode()
            + b"\n"
        )
        oid = self._object("commit", raw)
        self.commits[oid] = tree, parents
        return oid

    def commit(self):
        self.index = {
            path: self._file_entry(file) for path, file in self._files().items()
        }
        parents = (self.head,) if self.head else ()
        self.head = self.commit_tree(self.write_tree(), parents, "fixture")
        return self.head

    def tree(self, commit):
        return self.commits[commit][0]

    def stage(self, path):
        file = self.root / path
        self.index[os.fsencode(path)] = self._file_entry(file)

    def add_blob(self, path, data):
        self.index[path] = "100644", self._object("blob", data)

    def rename(self, source, destination):
        (self.root / source).rename(self.root / destination)
        old, new = os.fsencode(source), os.fsencode(destination)
        entry = self.index.pop(old)
        self.index[new] = entry
        self.renames[old] = new

    def detach(self, commit):
        old = self.trees[self.tree(self.head)]
        new = self.trees[self.tree(commit)]
        for path in old.keys() - new.keys():
            (self.root / os.fsdecode(path)).unlink()
        for path, (mode, oid) in new.items():
            target = self.root / os.fsdecode(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            assert mode == "100644"
            target.write_bytes(self.objects[oid][1])
        self.head = commit
        self.head_ref = b"HEAD"
        self.index = new.copy()

    def _ancestors(self, oid):
        found = set()
        pending = [oid]
        while pending:
            oid = pending.pop()
            if oid not in found:
                found.add(oid)
                pending.extend(self.commits[oid][1])
        return found

    def _merge_base(self, first, second):
        common = self._ancestors(first) & self._ancestors(second)
        bases = {
            oid
            for oid in common
            if not any(oid in self._ancestors(other) for other in common - {oid})
        }
        (base,) = bases
        return base.encode() + b"\n"

    def _batch(self, options, data):
        assert data.endswith(b"\n")
        response = []
        for line in data.splitlines():
            obj = self.objects.get(line.decode("ascii"))
            if obj is None:
                response.append(line + b" missing\n")
                continue
            kind, raw = obj
            response.append(line + f" {kind} {len(raw)}\n".encode())
            if options == "--batch":
                response.append(raw + b"\n")
        return b"".join(response)

    def _diff(self, old, new):
        changed = {
            path for path in old.keys() | new.keys() if old.get(path) != new.get(path)
        }
        records = []
        for source, destination in self.renames.items():
            if source not in new and destination not in old and source in old:
                if destination in new and old[source] == new[destination]:
                    records.append(
                        self._diff_row(
                            old[source], new[destination], "R100", source, destination
                        )
                    )
                    changed.difference_update((source, destination))
        for path in sorted(changed):
            left, right = old.get(path, _EMPTY), new.get(path, _EMPTY)
            if path not in old:
                status = "A"
            elif path not in new:
                status = "D"
            else:
                status = "M" if left[0][:3] == right[0][:3] else "T"
            records.append(self._diff_row(left, right, status, path))
        return b"".join(records)

    @staticmethod
    def _diff_row(left, right, status, *paths):
        old_mode, old_oid = left
        new_mode, new_oid = right
        header = f":{old_mode} {new_mode} {old_oid} {new_oid} {status}".encode()
        return b"\0".join((header, *paths, b""))

    def _query(self, args, env, data):
        membership = (
            "ls-files",
            "--others",
            "--exclude-per-directory=.gitignore",
            "-z",
        )
        if args[:4] == membership:
            files = self._files()
            assert not any(path.split(b"/")[-1] == b".gitignore" for path in files)
            if args == (*membership, "--ignored", "--directory"):
                return b""
            assert args == membership
            return b"".join(
                path + b"\0" for path in sorted(files.keys() - self.index.keys())
            )
        match args:
            case ("--version",):
                return b"git version 2.50.0\n"
            case ("rev-parse", "--show-toplevel"):
                return os.fsencode(self.root) + b"\n"
            case ("rev-parse", "--show-object-format"):
                return b"sha1\n"
            case ("rev-parse", "--verify", "HEAD"):
                return self.head.encode() + b"\n"
            case ("rev-parse", "--symbolic-full-name", "HEAD"):
                return self.head_ref + b"\n"
            case ("rev-parse", "--is-shallow-repository"):
                return b"false\n"
            case ("cat-file", "--batch" | "--batch-check" as operation):
                return self._batch(operation, data)
            case ("ls-files", "--stage", "-z"):
                return b"".join(
                    f"{mode} {oid} 0\t".encode() + path + b"\0"
                    for path, (mode, oid) in sorted(self.index.items())
                )
            case ("diff-tree", "--no-commit-id", "-r", *flags, old, new):
                assert tuple(flags) == _DIFF_FLAGS
                return self._diff(self.trees[old], self.trees[new])
            case ("diff-index", "--cached", index_flag, "-r", *flags, old):
                assert index_flag in {
                    "--ita-visible-in-index",
                    "--ita-invisible-in-index",
                }
                assert tuple(flags) == _DIFF_FLAGS
                return self._diff(self.trees[old], self.index)
            case (
                "-c",
                "advice.graftFileDeprecated=false",
                "merge-base",
                "--all",
                base,
                head,
            ):
                assert env["GIT_GRAFT_FILE"] == os.devnull
                return self._merge_base(base, head)
        raise AssertionError(f"Unexpected TIA Git arguments: {args!r}")

    def run(self, root, command, env, data=None):
        assert root == self.root
        executable = command[0]
        assert command[1 : 1 + len(_GIT_FLAGS)] == _GIT_FLAGS
        assert executable in {str(self.executable), str(self.legacy_executable)}
        assert env["GIT_CONFIG_NOSYSTEM"] == env["GIT_ATTR_NOSYSTEM"] == "1"
        assert env["GIT_CONFIG_GLOBAL"] == env["GIT_CONFIG_SYSTEM"] == os.devnull
        assert env["GIT_TERMINAL_PROMPT"] == "0" and env["LC_ALL"] == "C"
        args = command[1 + len(_GIT_FLAGS) :]
        if executable == str(self.legacy_executable):
            assert args == ("--version",) and data is None
            return subprocess.CompletedProcess(command, 129, b"", b"unknown option")
        assert data is None or args in {
            ("cat-file", "--batch"),
            ("cat-file", "--batch-check"),
        }
        return subprocess.CompletedProcess(
            command, 0, self._query(args, env, data), b""
        )


def guard_processes():
    active = True

    def reject(event, _arguments):
        if active and event in _PROCESS_EVENTS:
            raise AssertionError(
                f"Unexpected process launch during TIA selection: {event}"
            )

    def finish():
        nonlocal active
        active = False

    sys.addaudithook(reject)
    return finish
