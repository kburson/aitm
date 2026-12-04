"""Inventory recognizable direct Git, GitHub CLI, and HTTP call sites."""

import argparse
import ast
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import NamedTuple

POLICY = "tools/ci/external_call_policy.json"
CORE_SOURCE = "packages/aitm-core/src/aitm_core/"
LAUNCH = {
    "subprocess.run",
    "subprocess.Popen",
    "subprocess.call",
    "subprocess.check_call",
    "subprocess.check_output",
    "asyncio.create_subprocess_exec",
    "asyncio.create_subprocess_shell",
    "os.system",
    "os.popen",
    "os.execv",
    "os.execve",
    "os.posix_spawn",
    "os.posix_spawnp",
}
HTTP_MODULES = {"requests", "httpx", "urllib.request", "urllib3", "http.client"}
SHELL_COMMAND = re.compile(
    r"(?<![\w/.-])(?:/[^\s'\"();]+/)?(git|gh|curl|wget)(?=[\s'\";)\x60|&]|$)"
)
INLINE_API = re.compile(r"\b(?:github|octokit)\.(?:rest|graphql|request)\b")
CLIENT_FACTORIES = {
    "requests.Session",
    "httpx.Client",
    "httpx.AsyncClient",
    "urllib3.PoolManager",
    "http.client.HTTPConnection",
    "http.client.HTTPSConnection",
}
RAW_GIT = {"_git", "_run_git", "git_bytes", "git_text"}
CONTINUATION = re.compile(r"\\\r?\n[ \t]*")

FILESYSTEM_CALLS = {
    "os.open",
    "os.read",
    "os.write",
    "os.link",
    "os.symlink",
    "os.readlink",
    "os.stat",
    "os.lstat",
    "os.fstat",
    "os.scandir",
    "os.listdir",
    "os.fsync",
    "os.fdatasync",
    "os.mkdir",
    "os.makedirs",
    "os.chmod",
    "os.chown",
    "os.fchmod",
    "os.fchown",
    "os.unlink",
    "os.remove",
    "os.rmdir",
    "os.rename",
    "os.replace",
    "os.getxattr",
    "os.listxattr",
    "os.setxattr",
    "shutil.copy",
    "shutil.copy2",
    "shutil.copyfile",
    "shutil.copytree",
    "shutil.move",
    "shutil.rmtree",
    "fcntl.flock",
    "io.open",
    "builtins.open",
}
PATH_METHODS = {
    "read_text",
    "read_bytes",
    "write_text",
    "write_bytes",
    "unlink",
    "mkdir",
    "rmdir",
    "symlink_to",
    "hardlink_to",
}
SQLITE_OPENERS = {"sqlite3.connect", "sqlite3.dbapi2.connect"}


class Site(NamedTuple):
    path: str
    symbol: str
    family: str
    fingerprint: str

    @property
    def boundary(self):
        return self[:3]


def site(path, symbol, family, source):
    return Site(path, symbol, family, hashlib.sha256(source.encode()).hexdigest())


def family(executable):
    executable = PurePosixPath(executable).name
    if executable in {"git", "gh"}:
        return executable
    if executable in {"curl", "wget"}:
        return "http"
    return None


def shell_sites(path, symbol, source):
    sites = []
    for line in CONTINUATION.sub(" ", source).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for match in SHELL_COMMAND.finditer(line):
            sites.append(site(path, symbol, family(match[1]), line))
        for _ in INLINE_API.finditer(line):
            sites.append(site(path, symbol, "http", line))
    return sites


def native_family(node, called, bound, pathlib_receiver):
    method = node.func.attr if isinstance(node.func, ast.Attribute) else ""
    if bound and called in SQLITE_OPENERS:
        return "sqlite"
    if called in LAUNCH or method in {"subprocess_exec", "subprocess_shell"}:
        return "process"
    if (
        (bound and called in FILESYSTEM_CALLS)
        or (called == "open" and not bound)
        or method in PATH_METHODS
        or (method == "open" and pathlib_receiver)
        or (
            method == "replace"
            and called != "dataclasses.replace"
            and len(node.args) == 1
            and not node.keywords
        )
    ):
        return "filesystem"
    return None


class PythonScanner(ast.NodeVisitor):
    def __init__(self, path):
        self.path = path
        self.names = {}
        self.bindings = {}
        self.scope = []
        self.sites = []

    def dotted(self, expression):
        if isinstance(expression, ast.Name):
            return self.names.get(expression.id, expression.id)
        if isinstance(expression, ast.Attribute):
            root = self.dotted(expression.value)
            return f"{root}.{expression.attr}" if root else ""
        return ""

    def is_bound(self, expression):
        while isinstance(expression, ast.Attribute):
            expression = expression.value
        return isinstance(expression, ast.Name) and expression.id in self.names

    def visit_Import(self, node):
        for name in node.names:
            self.names[name.asname or name.name.split(".")[0]] = (
                name.name if name.asname else name.name.split(".")[0]
            )

    def visit_ImportFrom(self, node):
        if node.module and not node.level:
            for name in node.names:
                self.names[name.asname or name.name] = f"{node.module}.{name.name}"

    def executable(self, expression):
        if isinstance(expression, (ast.List, ast.Tuple)) and expression.elts:
            expression = expression.elts[0]
        if isinstance(expression, ast.Constant) and isinstance(expression.value, str):
            return expression.value
        return self.dotted(expression)

    def visit_Assign(self, node):
        self.generic_visit(node)
        for target in node.targets:
            self.bind(target, node.value)

    def visit_AnnAssign(self, node):
        self.generic_visit(node)
        if node.value is not None:
            self.bind(node.target, node.value)

    def bind(self, target, expression):
        if not isinstance(target, ast.Name):
            return
        value = self.executable(expression)
        if isinstance(expression, ast.Call):
            factory = self.dotted(expression.func)
            if factory in CLIENT_FACTORIES or factory == "pathlib.Path":
                value = factory
        self.bindings[target.id] = ast.dump(expression, include_attributes=False)
        if value:
            self.names[target.id] = value
        else:
            self.names.pop(target.id, None)

    def visit_FunctionDef(self, node):
        self.scope.append(node.name)
        old, bindings = self.names.copy(), self.bindings.copy()
        args = (
            node.args.posonlyargs
            + node.args.args
            + node.args.kwonlyargs
            + [node.args.vararg, node.args.kwarg]
        )
        for arg in args:
            if arg:
                self.names.pop(arg.arg, None)
                self.bindings.pop(arg.arg, None)
        self.generic_visit(node)
        self.names, self.bindings = old, bindings
        self.scope.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        self.scope.append(node.name)
        old, bindings = self.names.copy(), self.bindings.copy()
        self.generic_visit(node)
        self.names, self.bindings = old, bindings
        self.scope.pop()

    def visit_Call(self, node):
        called = self.dotted(node.func)
        symbol = ".".join(self.scope) or "<module>"
        operation = ast.dump(node, include_attributes=False)
        arg = next(iter(node.args), None)
        if arg is None:
            arg = next(
                (keyword.value for keyword in node.keywords if keyword.arg == "args"),
                None,
            )
        if isinstance(arg, ast.Name):
            operation += self.bindings.get(arg.id, "")
        bound = self.is_bound(node.func)
        owner = node.func.value if isinstance(node.func, ast.Attribute) else None
        path_type = self.dotted(owner.func if isinstance(owner, ast.Call) else owner)
        if native := native_family(node, called, bound, path_type == "pathlib.Path"):
            self.sites.append(site(self.path, symbol, native, operation))
        inline_http_client = (
            isinstance(owner, ast.Call)
            and self.is_bound(owner.func)
            and path_type in CLIENT_FACTORIES
        )
        if inline_http_client or (
            bound
            and called not in CLIENT_FACTORIES
            and any(
                called == module or called.startswith(module + ".")
                for module in HTTP_MODULES
            )
        ):
            self.sites.append(site(self.path, symbol, "http", operation))
        elif called.rsplit(".", 1)[-1] in RAW_GIT:
            self.sites.append(site(self.path, symbol, "git", operation))
        elif arg is not None and (
            called in LAUNCH or called.rsplit(".", 1)[-1] in {"command", "run_bounded"}
        ):
            executable = self.executable(arg)
            if isinstance(executable, str):
                if kind := family(executable):
                    self.sites.append(site(self.path, symbol, kind, operation))
                elif " " in executable:
                    matches = shell_sites(self.path, symbol, executable)
                    self.sites.extend(
                        site(self.path, symbol, row.family, operation)
                        for row in matches
                    )
        self.generic_visit(node)


def python_sites(path, source):
    scanner = PythonScanner(path)
    scanner.visit(ast.parse(source, filename=path))
    return scanner.sites


def workflow_sites(path, source):
    import yaml

    document = yaml.safe_load(source) or {}
    result = []
    for job, config in document.get("jobs", {}).items():
        steps = config.get("steps", ())
        labels = [
            str(step.get("id") or step.get("name") or index)
            for index, step in enumerate(steps, 1)
        ]
        counts = Counter(labels)
        for index, (label, step) in enumerate(zip(labels, steps, strict=True), 1):
            symbol = f"{job}/{label}"
            if counts[label] > 1:
                symbol += f"/step-{index}"
            result.extend(shell_sites(path, symbol, step.get("run", "")))
            if str(step.get("uses", "")).startswith("actions/github-script@"):
                result.extend(
                    shell_sites(
                        path, symbol, (step.get("with") or {}).get("script", "")
                    )
                )
    return result


def make_sites(path, source):
    symbol = "<makefile>"
    lines = []
    result = []
    for line in source.splitlines():
        if line.startswith("\t"):
            lines.append(line)
        elif match := re.match(r"^([^\s:#=][^:#=]*?):(?!=)", line):
            result.extend(shell_sites(path, symbol, "\n".join(lines)))
            symbol = match[1].strip()
            _, separator, recipe = line[match.end() :].partition(";")
            lines = [recipe] if separator else []
    result.extend(shell_sites(path, symbol, "\n".join(lines)))
    return result


def script_sites(path, source):
    return shell_sites(path, "<script>", source)


def project_sites(root, paths):
    result = []
    for path in sorted(paths):
        parts = PurePosixPath(path).parts
        suffix = PurePosixPath(path).suffix
        if (
            suffix == ".py"
            and (parts[0] == "tools" or parts[0] == "packages" and "src" in parts)
            and not {"tests", "fixtures", "native-tests"} & set(parts)
        ):
            scan = python_sites
        elif suffix in {".yml", ".yaml"} and (
            parts[:2] == (".github", "workflows")
            or path == "tools/board_sync/planning-relay.yml"
        ):
            scan = workflow_sites
        elif path == "Makefile":
            scan = make_sites
        elif suffix == ".sh":
            if {"tests", "fixtures", "native-tests"} & set(parts):
                continue
            scan = script_sites
        else:
            continue
        source = root / path
        if not source.is_file() or source.is_symlink():
            raise ValueError(f"expected a regular source file: {path}")
        result.extend(scan(path, source.read_text(encoding="utf-8")))
    return result


def violations(actual, runner, adapter_boundaries):
    remaining = Counter(row for row in actual if row.boundary not in adapter_boundaries)
    return sorted((remaining - Counter(runner)).elements())


def git(*args):
    return subprocess.check_output(["git", *args])


def core_git_host_boundary(boundary):
    path, _, family = boundary
    return path.startswith(CORE_SOURCE) and family in {"gh", "http"}


def unique_policy_members(pairs):
    members = dict(pairs)
    if len(members) != len(pairs):
        raise ValueError("duplicate external call policy member")
    return members


def is_policy_row(row, size):
    return (
        isinstance(row, list)
        and len(row) == size
        and all(isinstance(field, str) and field for field in row)
    )


def read_policy(data, *, historical=False):
    document = json.loads(data, object_pairs_hook=unique_policy_members)
    keys = {"adapters", "runner"}
    if not isinstance(document, dict) or (
        document.keys() != keys
        and (not historical or document.keys() != keys | {"legacy"})
    ):
        raise ValueError("invalid external call policy keys")
    if any(not isinstance(document[key], list) for key in keys):
        raise ValueError("external call policy permissions must be arrays")

    legacy = document.get("legacy", [])
    if not isinstance(legacy, list) or any(not is_policy_row(row, 4) for row in legacy):
        raise ValueError("invalid historical legacy policy entries")

    if any(
        not isinstance(row, dict)
        or row.keys() != {"boundary", "reason"}
        or not is_policy_row(row["boundary"], 3)
        or not isinstance(row["reason"], str)
        or not row["reason"].strip()
        for row in document["adapters"]
    ):
        raise ValueError("adapter permissions require an exact boundary and reason")
    adapters = {tuple(row["boundary"]) for row in document["adapters"]}
    if any(
        not isinstance(row, dict)
        or row.keys() != {"site", "reason"}
        or not is_policy_row(row["site"], 4)
        or not isinstance(row["reason"], str)
        or not row["reason"].strip()
        for row in document["runner"]
    ):
        raise ValueError("runner permissions require an exact site and reason")
    runner = [Site(*row["site"]) for row in document["runner"]]
    if (
        any(core_git_host_boundary(tuple(row[:3])) for row in legacy)
        or any(core_git_host_boundary(row.boundary) for row in runner)
        or any(
            core_git_host_boundary(boundary)
            and not boundary[0].startswith(CORE_SOURCE + "providers/")
            for boundary in adapters
        )
    ):
        raise ValueError(
            "Core Git host permission requires an exact provider adapter boundary"
        )
    return adapters, runner


def check_base(base):
    if not re.fullmatch(r"[0-9a-f]{40}", base):
        raise ValueError("external call policy requires an exact trusted base")
    read_policy(git("show", f"{base}:{POLICY}"), historical=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base")
    args = parser.parse_args()
    adapters, runner = read_policy(Path(POLICY).read_bytes())
    if args.base:
        check_base(args.base)
    paths = git("ls-files", "-z").decode().rstrip("\0").split("\0")
    actual = project_sites(Path.cwd(), paths)
    findings = violations(actual, runner, adapters)
    for path, symbol, kind, fingerprint in findings:
        print(f"{path}:{symbol}: external {kind} call ({fingerprint[:12]})")
    remaining = Counter(row for row in actual if row.boundary not in adapters)
    for path, symbol, kind, fingerprint in sorted(
        (Counter(runner) - remaining).elements()
    ):
        print(f"{path}:{symbol}: retire stale runner {kind} entry ({fingerprint[:12]})")
    return remaining != Counter(runner)


if __name__ == "__main__":
    raise SystemExit(main())
