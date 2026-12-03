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
    def __init__(self, root, monkeypatch, *, git_module=None, keep_tool_path=False):
        self.root = root.resolve()
        (self.root / ".git").mkdir()
        self.head = None
        self.head_ref = b"refs/heads/trunk"
        self.index = {}
        self.intent = set()
        self.unmerged = {}
        self.objects = {}
        self.trees = {}
        self.commits = {}
        self.renames = {}
        self.assume_unchanged = set()
        self.install(monkeypatch, git_module=git_module, keep_tool_path=keep_tool_path)

    def install(self, monkeypatch, *, git_module=None, keep_tool_path=False):
        if git_module is None:
            from tia import snapshot as git_module

        metadata = self.root / ".git"
        self.empty_path = str(metadata / "empty")
        self.legacy_executable = metadata / "legacy" / "git"
        self.executable = metadata / "current" / "git"
        paths = [
            self.empty_path,
            str(self.legacy_executable.parent),
            str(self.executable.parent),
        ]
        if keep_tool_path:
            paths.append(os.environ["PATH"])
        monkeypatch.setenv("PATH", os.pathsep.join(paths))
        monkeypatch.setattr(git_module.GitReader, "_run_git", staticmethod(self.run))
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

    def _ignored(self, path):
        parts = path.split(b"/")
        for depth in range(len(parts)):
            directory = self.root / os.fsdecode(b"/".join(parts[:depth]))
            rules = directory / ".gitignore"
            if not rules.is_file():
                continue
            for rule in rules.read_bytes().splitlines():
                if rule in (b"", b"#"):
                    continue
                if rule.endswith(b"/"):
                    directory_name = rule[:-1]
                    if directory_name in parts[depth:-1]:
                        stop = parts.index(directory_name, depth) + 1
                        return b"/".join(parts[:stop]) + b"/"
                elif rule == b"*" or rule == parts[-1]:
                    return path
        return None

    def _index_rows(self):
        rows = [(path, mode, oid, 0) for path, (mode, oid) in self.index.items()]
        rows.extend(
            (path, mode, oid, stage)
            for path, stages in self.unmerged.items()
            for mode, oid, stage in stages
        )
        return b"".join(
            f"{mode} {oid} {stage}\t".encode() + path + b"\0"
            for path, mode, oid, stage in sorted(rows)
        )

    def _write_index(self):
        (self.root / ".git/index").write_bytes(self._index_rows())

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

    def seed_object(self, kind, raw):
        oid = self._object(kind, raw)
        if kind == "tree":
            self.trees[oid] = {}
        return oid

    def seed_tree(self, entries):
        oid = self._tree_body(entries)
        self.trees[oid] = entries.copy()
        return oid

    def write_tree(self):
        return self.seed_tree(self.index)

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

    def commit(self, message="fixture"):
        self.index = {
            path: self._file_entry(file)
            for path, file in self._files().items()
            if path in self.index or self._ignored(path) is None
        }
        self._write_index()
        parents = (self.head,) if self.head else ()
        self.head = self.commit_tree(self.write_tree(), parents, message)
        return self.head

    def tree(self, commit):
        return self.commits[commit][0]

    def stage(self, path):
        file = self.root / path
        self.index[os.fsencode(path)] = self._file_entry(file)
        self._write_index()

    def add_blob(self, path, data):
        self.set_index(path, "100644", self._object("blob", data))

    def set_index(self, path, mode, oid):
        self.index[path] = mode, oid
        self._write_index()

    def stage_unmerged(self, path, *stages):
        del self.index[path]
        self.unmerged[path] = stages
        self._write_index()

    def mark_intent(self, path):
        assert (self.root / os.fsdecode(path)).is_file()
        self.intent.add(path)
        self.add_blob(path, b"")

    def staged_remove(self, path):
        (self.root / os.fsdecode(path)).unlink()
        del self.index[path]
        self._write_index()

    def set_assume_unchanged(self, path):
        assert path in self.index
        self.assume_unchanged.add(path)

    def _porcelain_status(self):
        changed = {
            path
            for path, file in self._files().items()
            if path not in self.assume_unchanged
            and self._file_entry(file) != self.index.get(path)
        }
        return b"".join(b" M " + path + b"\n" for path in sorted(changed))

    def declare_rename(self, source, destination, *, score="100"):
        self.renames[source] = (destination, score)

    def rename(self, source, destination):
        (self.root / source).rename(self.root / destination)
        old, new = os.fsencode(source), os.fsencode(destination)
        entry = self.index.pop(old)
        self.index[new] = entry
        self.declare_rename(old, new)
        self._write_index()

    def detach(self, commit):
        old = self.trees[self.tree(self.head)] if self.head else {}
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
        self._write_index()

    def write_metadata(self, name, data):
        target = self.root / ".git" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    def replace(self, old, new):
        assert old in self.objects and new in self.objects
        self.write_metadata(f"refs/replace/{old}", new.encode() + b"\n")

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
        return b"".join(base.encode() + b"\n" for base in sorted(bases))

    def _batch(self, options, data, *, replace_objects):
        assert data.endswith(b"\n")
        response = []
        for line in data.splitlines():
            oid = line.decode("ascii")
            replacement = self.root / ".git/refs/replace" / oid
            if replace_objects and replacement.is_file():
                oid = replacement.read_text(encoding="ascii").strip()
            obj = self.objects.get(oid)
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
        for source, (destination, score) in self.renames.items():
            if (
                source in old
                and source not in new
                and destination in new
                and destination not in old
            ):
                assert old[source][0][:3] == new[destination][0][:3]
                if score == "100" and old[source] != new[destination]:
                    continue
                records.append(
                    self._diff_row(
                        old[source], new[destination], f"R{score}", source, destination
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

    def _query(self, args, env, data, *, replace_objects):
        membership = (
            "ls-files",
            "--others",
            "--exclude-per-directory=.gitignore",
            "-z",
        )
        if args[:4] == membership:
            paths = self._files().keys() - self.index.keys() - self.unmerged.keys()
            ignored = {path: self._ignored(path) for path in paths}
            if args == (*membership, "--ignored", "--directory"):
                result = {path for path in ignored.values() if path is not None}
            else:
                assert args == membership
                result = {path for path, rule in ignored.items() if rule is None}
            return b"".join(path + b"\0" for path in sorted(result))
        match args:
            case ("--version",):
                return b"git version 2.50.0\n"
            case ("rev-parse", "--show-toplevel"):
                return os.fsencode(self.root) + b"\n"
            case ("rev-parse", "--show-object-format"):
                return b"sha1\n"
            case ("rev-parse", "--verify", "--end-of-options", ref):
                assert ref.endswith("^{commit}")
                oid = ref.removesuffix("^{commit}")
                return oid.encode() + b"\n" if oid in self.commits else None
            case ("config", "--get", "remote.origin.url"):
                return None
            case ("rev-parse", "--verify", "HEAD"):
                return self.head.encode() + b"\n"
            case ("rev-parse", "--symbolic-full-name", "HEAD"):
                return self.head_ref + b"\n"
            case ("rev-parse", "--is-shallow-repository"):
                return (
                    b"true\n" if (self.root / ".git/shallow").is_file() else b"false\n"
                )
            case ("cat-file", "--batch" | "--batch-check" as operation):
                return self._batch(operation, data, replace_objects=replace_objects)
            case ("ls-files", "--stage", "-z"):
                return self._index_rows()
            case ("status", "--porcelain"):
                return self._porcelain_status()
            case ("diff-tree", "--no-commit-id", "-r", *flags, old, new):
                assert tuple(flags) == _DIFF_FLAGS
                return self._diff(self.trees[old], self.trees[new])
            case ("diff-index", "--cached", index_flag, "-r", *flags, old):
                assert index_flag in {
                    "--ita-visible-in-index",
                    "--ita-invisible-in-index",
                }
                assert tuple(flags) == _DIFF_FLAGS
                entries = self.index
                if index_flag == "--ita-invisible-in-index":
                    entries = {
                        path: row
                        for path, row in entries.items()
                        if path not in self.intent
                    }
                return self._diff(self.trees[old], entries)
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
        replacement_disabled = command[1] == "--no-replace-objects"
        options = _GIT_FLAGS if replacement_disabled else _GIT_FLAGS[1:]
        assert command[1 : 1 + len(options)] == options
        assert executable in {str(self.executable), str(self.legacy_executable)}
        assert env["GIT_CONFIG_NOSYSTEM"] == env["GIT_ATTR_NOSYSTEM"] == "1"
        assert env["GIT_CONFIG_GLOBAL"] == env["GIT_CONFIG_SYSTEM"] == os.devnull
        assert env["GIT_TERMINAL_PROMPT"] == "0" and env["LC_ALL"] == "C"
        assert set(env).isdisjoint({"GIT_DIR", "GIT_WORK_TREE", "GIT_EXTERNAL_DIFF"})
        args = command[1 + len(options) :]
        if executable == str(self.legacy_executable):
            assert args == ("--version",) and data is None
            return subprocess.CompletedProcess(command, 129, b"", b"unknown option")
        assert data is None or args in {
            ("cat-file", "--batch"),
            ("cat-file", "--batch-check"),
        }
        output = self._query(args, env, data, replace_objects=not replacement_disabled)
        return subprocess.CompletedProcess(
            command, int(output is None), output or b"", b""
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
