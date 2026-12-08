"""Fast unit contracts for offline installer inputs and runtime preparation."""

import errno
import hashlib
import io
import json
import os
import shlex
import stat
from pathlib import Path
from types import MappingProxyType, SimpleNamespace
from unittest.mock import Mock, call
from uuid import UUID
from zipfile import ZipFile, ZipInfo

import pytest

from aitm_usage import install
from aitm_usage.backup import BackupReceipt
from aitm_usage.ledger import Ledger, LedgerIdentity

_VERSION = "7.8.9"
_PYTHON_VERSION = "3.13.9"
_ENVIRONMENT = "venv-" + "b" * 32
_WHEEL_NAME = "aitm_usage-7.8.9-py3-none-any.whl"
_DIST = "aitm_usage-7.8.9.dist-info"
_METADATA = b"Metadata-Version: 2.1\nName: aitm-usage\nVersion: 7.8.9\nRequires-Python: >=3.13\n"
_TAGS = b"Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
_ENTRY = b"[console_scripts]\naitm-usage = aitm_usage.cli:main\n"
_FILES = MappingProxyType(
    {
        "aitm_usage/__init__.py": b"# package\n",
        "aitm_usage/cli.py": b"def main():\n    return 0\n",
        "aitm_usage/defaults.json": b'{"poll": 15}\n',
        f"{_DIST}/METADATA": _METADATA,
        f"{_DIST}/WHEEL": _TAGS,
        f"{_DIST}/entry_points.txt": _ENTRY,
        f"{_DIST}/RECORD": b"",
    }
)
_BASE_BYTES = b"pinned interpreter marker"
_PROJECT = UUID(int=637)
_FINGERPRINTS = (
    (1095324757, 1, "3ee836684b5f5ca48469f3abde2779cd317c58df883f8520a8fb3c64dbcfdfe2"),
    (1095324757, 2, "5ffeebbe0c33eddf191bfc2690e4755c2887a44dace035755362c135a5354bfa"),
    (1095324757, 3, "619c4da135792a2786138e6e0022ed8fa2e957f1db1bc51494d0df0d739a6ab0"),
)


def _unexpected(*args, **kwargs):
    pytest.fail(f"unexpected installer boundary call: {args!r}, {kwargs!r}")


@pytest.fixture(autouse=True)
def no_processes(monkeypatch):
    monkeypatch.setattr(install, "subprocess", SimpleNamespace(run=_unexpected))


def _archive(files=_FILES):
    data = io.BytesIO()
    with ZipFile(data, "w") as archive:
        for path, content in files.items():
            archive.writestr(path, content)
    return data.getvalue()


@pytest.fixture(scope="module")
def approved_wheel_bytes():
    """Share the immutable archive and digest across fresh runtime filesystems."""
    blob = _archive()
    return blob, _digest(blob)


def _observe_installer_filesystem(monkeypatch, **operations):
    filesystem = Mock(wraps=install._filesystem)
    for name, operation in operations.items():
        setattr(filesystem, name, operation)
    monkeypatch.setattr(install, "_filesystem", filesystem)
    return filesystem


def _write_private(path, contents, mode=0o600):
    path.write_bytes(contents)
    path.chmod(mode)


def _digest(contents):
    return hashlib.sha256(contents).hexdigest()


@pytest.mark.parametrize("extra_line", [b"", b"\n"], ids=["standard", "trailing-line"])
def test_wheel_preserves_all_members_and_accepts_explicit_directories(
    tmp_path, extra_line
):
    files = {**_FILES, f"{_DIST}/entry_points.txt": _ENTRY + extra_line}
    data = _archive({**files, "aitm_usage/": b"", f"{_DIST}/": b""})
    path = tmp_path.resolve() / _WHEEL_NAME
    _write_private(path, data)

    wheel = install._wheel(path, None, private=True)

    assert (wheel.version, wheel.digest, wheel.data) == (_VERSION, _digest(data), data)
    assert wheel.files == {Path(name): contents for name, contents in files.items()}


@pytest.mark.parametrize(
    ("name", "data", "message"),
    [
        pytest.param(
            "aitm_usage-7.8.9-cp313-linux.whl",
            b"invalid archive",
            "Expected a supported aitm-usage wheel",
            id="unsupported-filename",
        ),
        pytest.param(
            _WHEEL_NAME, b"invalid archive", "Invalid aitm-usage wheel", id="bad-zip"
        ),
    ],
)
def test_wheel_rejects_invalid_archive_envelope(name, data, message):
    with pytest.raises(install.InstallError, match=f"^{message}$"):
        install._wheel_metadata(Path(name), data)


def test_wheel_requires_retained_bytes(tmp_path):
    path = tmp_path.resolve() / _WHEEL_NAME

    with pytest.raises(install.InstallError, match="^Required wheel is unavailable$"):
        install._wheel(path, None, private=True)


@pytest.mark.parametrize(
    ("member", "contents", "message"),
    [
        pytest.param(
            "AITM_USAGE/CLI.py",
            b"case collision",
            "Unsupported wheel size or duplicate path",
            id="case-collision",
        ),
        pytest.param(
            "aitm_usage/../escape.py",
            b"escape",
            "Unsupported wheel path",
            id="traversal",
        ),
        pytest.param(
            "aitm_usage/hook.so",
            b"extension",
            "Unsupported pure-wheel file",
            id="native-code",
        ),
        pytest.param(
            "other_package/module.py",
            b"extra",
            "Unsupported pure-wheel file",
            id="extra-package",
        ),
        pytest.param(
            f"{_DIST}/extra",
            b"extra",
            "Unsupported pure-wheel file",
            id="extra-metadata",
        ),
        pytest.param(
            "aitm_usage/orphan/",
            b"",
            "Incomplete pure-wheel contents",
            id="orphan-directory",
        ),
        pytest.param(
            "aitm_usage/cli.py",
            None,
            "Incomplete pure-wheel contents",
            id="missing-console",
        ),
        pytest.param(
            f"{_DIST}/RECORD",
            None,
            "Incomplete pure-wheel contents",
            id="missing-record",
        ),
        pytest.param(
            f"{_DIST}/entry_points.txt",
            b"[console_scripts]\naitm-usage = aitm_usage.hook:run\n",
            "Incomplete pure-wheel contents",
            id="altered-entry-point",
        ),
    ],
)
def test_wheel_rejects_unauthorized_member(member, contents, message):
    files = dict(_FILES)
    if contents is None:
        del files[member]
    else:
        files[member] = contents

    with pytest.raises(install.InstallError, match=f"^{message}$"):
        install._wheel_metadata(Path(_WHEEL_NAME), _archive(files))


def test_wheel_rejects_a_member_marked_as_a_symlink():
    member = ZipInfo("aitm_usage/linked.py")
    member.create_system = 3
    member.external_attr = (stat.S_IFLNK | 0o777) << 16

    with pytest.raises(install.InstallError, match="^Unsupported wheel path$"):
        install._wheel_metadata(
            Path(_WHEEL_NAME), _archive({**_FILES, member: b"cli.py"})
        )


def test_wheel_rejects_too_many_members():
    files = {f"aitm_usage/file{index}.py": b"" for index in range(4097)}

    with pytest.raises(
        install.InstallError, match="^Unsupported wheel size or duplicate path$"
    ):
        install._wheel_metadata(Path(_WHEEL_NAME), _archive(files))


def test_wheel_limits_expanded_size_before_reading_members(monkeypatch):
    data = _archive()
    monkeypatch.setattr(install, "_WHEEL_LIMIT", 1)

    class HeadersOnlyZip(ZipFile):
        def read(self, *args, **kwargs):
            _unexpected(*args, **kwargs)

    monkeypatch.setattr(install, "ZipFile", HeadersOnlyZip)

    with pytest.raises(
        install.InstallError, match="^Unsupported wheel size or duplicate path$"
    ):
        install._wheel_metadata(Path(_WHEEL_NAME), data)


@pytest.mark.parametrize(
    ("file", "original", "unexpected"),
    [
        pytest.param("METADATA", b"Name: aitm-usage", b"Name: other", id="name"),
        pytest.param("METADATA", b"Version: 7.8.9", b"Version: 1.2.3", id="version"),
        pytest.param("METADATA", b">=3.13", b">=3.12", id="python"),
        pytest.param(
            "WHEEL", b"Wheel-Version: 1.0", b"Wheel-Version: 2.0", id="wheel-version"
        ),
        pytest.param("WHEEL", b"py3-none-any", b"cp313-none-any", id="tag"),
        pytest.param(
            "WHEEL", b"Purelib: true", b"Purelib: false", id="platform-layout"
        ),
    ],
)
def test_wheel_rejects_metadata_drift(file, original, unexpected):
    path = f"{_DIST}/{file}"
    files = {**_FILES, path: _FILES[path].replace(original, unexpected)}

    with pytest.raises(install.InstallError, match="^Unsupported wheel metadata$"):
        install._wheel_metadata(Path(_WHEEL_NAME), _archive(files))


@pytest.mark.parametrize(
    "path",
    [
        "python",
        "/opt/../python",
        "/",
        "/opt/py\nthon",
        "/opt/py\rthon",
        "/opt/py\0thon",
    ],
    ids=["relative", "traversal", "nameless", "newline", "return", "nul"],
)
def test_runtime_input_refuses_noncanonical_path_before_validating_ancestry(
    monkeypatch, path
):
    monkeypatch.setattr(install, "_validated_path", _unexpected)

    with pytest.raises(
        install.InstallError, match="^Expected an absolute canonical runtime path$"
    ):
        install._read_owned(Path(path), private=False, limit=1)


def test_runtime_input_refuses_missing_ancestry_before_open(tmp_path, monkeypatch):
    path = tmp_path.resolve() / "missing" / "python"
    _observe_installer_filesystem(monkeypatch, open_directory=_unexpected)

    with pytest.raises(
        install.InstallError, match="^service or runtime ancestry is unavailable$"
    ):
        install._read_owned(path, private=False, limit=1)


def _assert_closed(descriptor):
    with pytest.raises(OSError) as captured:
        os.fstat(descriptor)
    assert captured.value.errno == errno.EBADF


@pytest.mark.parametrize("phase", ["opening", "recheck"])
def test_runtime_input_closes_parent_when_ancestry_changes(
    tmp_path, monkeypatch, phase
):
    path = tmp_path.resolve() / "python"
    _write_private(path, _BASE_BYTES)
    validate = install._validated_path
    opened = []
    filesystem = install._filesystem
    validation_calls = []

    def validate_ancestry(target, *, directory, allow_missing, filesystem):
        assert target == path.with_name(".usage-parent-validation")
        assert not directory and allow_missing
        assert filesystem is install._filesystem
        observed = validate(
            target,
            directory=directory,
            allow_missing=allow_missing,
            filesystem=filesystem,
        )
        validation_calls.append(target)
        if len(validation_calls) == (1 if phase == "opening" else 2):
            device, inode = observed[-1]
            return (*observed[:-1], (device, inode + 1))
        return observed

    def open_directory(target):
        assert target == path.parent
        opened.append(filesystem.open_directory(target))
        return opened[-1]

    def open_entry(parent, name):
        assert phase == "recheck"
        assert name == path.name and parent == opened[0]
        return filesystem.open_read_at(parent, name)

    monkeypatch.setattr(install, "_validated_path", validate_ancestry)
    _observe_installer_filesystem(
        monkeypatch, open_directory=open_directory, open_read_at=open_entry
    )

    with pytest.raises(
        install.InstallError, match="^service or runtime ancestry changed$"
    ):
        install._read_owned(path, private=False, limit=len(_BASE_BYTES))

    (parent,) = opened
    _assert_closed(parent)


@pytest.mark.parametrize("change", ["size", "inode", "mtime", "ctime"])
def test_runtime_input_closes_leaf_after_size_or_custody_failure(
    tmp_path, monkeypatch, change
):
    path = tmp_path.resolve() / "python"
    _write_private(path, _BASE_BYTES)
    filesystem = install._filesystem
    opened = []

    def open_entry(parent, name):
        assert name == path.name
        assert os.fstat(parent).st_ino == path.parent.stat().st_ino
        descriptor = filesystem.open_read_at(parent, name)
        opened.append(descriptor)
        return descriptor

    def stat_entry(parent, name):
        assert name == path.name
        observed = filesystem.entry_info(parent, name)
        fields = {
            "st_dev": observed.st_dev,
            "st_ino": observed.st_ino,
            "st_mtime_ns": observed.st_mtime_ns,
            "st_ctime_ns": observed.st_ctime_ns,
        }
        field = {"inode": "st_ino", "mtime": "st_mtime_ns", "ctime": "st_ctime_ns"}.get(
            change
        )
        if field is not None:
            fields[field] += 1
        return SimpleNamespace(**fields)

    _observe_installer_filesystem(
        monkeypatch, open_read_at=open_entry, entry_info=stat_entry
    )
    limit = len(_BASE_BYTES) - (change == "size")

    with pytest.raises(
        install.InstallError, match="^Runtime input changed or exceeds its limit$"
    ):
        install._read_owned(path, private=False, limit=limit)

    (descriptor,) = opened
    _assert_closed(descriptor)


@pytest.mark.parametrize("unsafe", ["fifo", "owner", "group-write", "world-write"])
def test_runtime_input_rejects_unsafe_nonprivate_file(tmp_path, monkeypatch, unsafe):
    path = tmp_path.resolve() / "python"
    _write_private(path, _BASE_BYTES)
    if unsafe in {"fifo", "owner"}:
        observed = path.stat()
        real_fstat = os.fstat

        def fstat(descriptor):
            found = real_fstat(descriptor)
            if os.path.samestat(found, observed):
                return SimpleNamespace(
                    st_mode=stat.S_IFIFO | 0o600 if unsafe == "fifo" else found.st_mode,
                    st_uid=os.geteuid() + 1 if unsafe == "owner" else found.st_uid,
                )
            return found

        _observe_installer_filesystem(monkeypatch, descriptor_info=fstat)
    else:
        path.chmod(0o620 if unsafe == "group-write" else 0o602)

    with pytest.raises(install.InstallError, match="^Unsafe runtime input$"):
        install._read_owned(path, private=False, limit=len(_BASE_BYTES))


def test_runtime_input_requires_private_mode_for_retained_wheel(tmp_path):
    path = tmp_path.resolve() / _WHEEL_NAME
    _write_private(path, _archive(), mode=0o640)

    with pytest.raises(install.LedgerError, match="^Unsafe private ledger path$"):
        install._wheel(path, None, private=True)


def _python_probe(host):
    return [
        str(host),
        "-I",
        "-S",
        "-B",
        "-c",
        "import platform,sys\n"
        "assert sys.version_info >= (3,13) and sys.prefix == sys.base_prefix\n"
        "assert sys.flags.no_site and sys.flags.isolated\n"
        "print(platform.python_version())",
    ]


def _process_runner(monkeypatch, *expected):
    calls = []

    def run(argv, timeout):
        assert len(calls) < len(expected), f"unexpected process: {argv!r}"
        command, deadline, response = expected[len(calls)]
        assert (argv, timeout) == (command, deadline)
        calls.append(argv)
        if callable(response):
            return response()
        returncode, stdout = response
        return SimpleNamespace(returncode=returncode, stdout=stdout)

    monkeypatch.setattr(
        install,
        "USAGE_LAUNCHER",
        SimpleNamespace(
            probe_python=lambda executable, args, timeout: run(
                [str(executable), "-I", "-S", "-B", *args], timeout
            ),
            probe_console=lambda executable, timeout: run(
                [str(executable), "--version"], timeout
            ),
        ),
    )
    return calls


@pytest.mark.parametrize("reason", ["missing", "not-executable"])
def test_pinned_interpreter_is_refused_without_probe(tmp_path, reason):
    path = tmp_path.resolve() / "python"
    if reason == "not-executable":
        _write_private(path, _BASE_BYTES)

    with pytest.raises(
        install.InstallError, match="^Pinned Python interpreter is unavailable$"
    ):
        install._interpreter(path)


@pytest.mark.parametrize(
    ("response", "message"),
    [
        pytest.param(
            (2, "3.13.9\n"),
            "Pinned Python environment verification failed",
            id="process-failure",
        ),
        pytest.param(
            (0, "Python 3.13.9\n"), "Unsupported pinned Python version", id="bad-output"
        ),
        pytest.param((0, " 3.13.9\n"), None, id="valid"),
    ],
)
def test_pinned_interpreter_uses_isolated_process_and_checks_output(
    tmp_path, monkeypatch, response, message
):
    path = tmp_path.resolve() / "python"
    _write_private(path, _BASE_BYTES, 0o700)
    command = _python_probe(path)
    calls = _process_runner(monkeypatch, (command, 120, response))

    if message:
        with pytest.raises(install.InstallError, match=f"^{message}$"):
            install._interpreter(path)
    else:
        assert install._interpreter(path) == "3.13.9"
    assert calls == [command]


@pytest.fixture
def runtime_paths(tmp_path, approved_wheel_bytes):
    root = tmp_path.resolve()
    project = root / "project"
    project.mkdir(mode=0o700)
    key = b"r" * 32
    ledger = Ledger(project, LedgerIdentity(_PROJECT, _digest(key), 3), key)
    base = root / "python"
    _write_private(base, _BASE_BYTES, 0o700)
    wheel_bytes, digest = approved_wheel_bytes
    wheel = install._Wheel(
        _VERSION,
        digest,
        wheel_bytes,
        {Path(name): data for name, data in _FILES.items()},
    )
    directory = project / "versions" / f"7.8.9-{digest}"
    environment = directory / _ENVIRONMENT
    return SimpleNamespace(
        ledger=ledger,
        base=base,
        wheel=wheel,
        retained=project / "wheels" / digest / _WHEEL_NAME,
        directory=directory,
        environment=environment,
        site=environment / "lib" / "python3.13" / "site-packages",
        executable=environment / "bin" / "aitm-usage",
        python=environment / "bin" / "python",
        receipt=directory / "runtime.json",
    )


@pytest.mark.parametrize("part", ["root", "version", "environment", "executable"])
def test_runtime_layout_rejects_paths_outside_the_exact_owned_layout(
    runtime_paths, part
):
    paths = runtime_paths
    candidates = {
        "root": paths.ledger.root
        / "foreign"
        / paths.executable.relative_to(paths.ledger.root / "versions"),
        "version": paths.directory.with_name("latest")
        / paths.executable.relative_to(paths.directory),
        "environment": paths.environment.with_name("venv-latest")
        / paths.executable.relative_to(paths.environment),
        "executable": paths.executable.with_name("foreign-console"),
    }

    with pytest.raises(
        install.InstallError,
        match="^Executable is outside the owned version environment$",
    ):
        install._runtime_layout(paths.ledger, candidates[part])


def _config(base):
    return (
        f"home = {base.parent}\n"
        "include-system-site-packages = false\n"
        "version = 3.13.9\n"
        f"executable = {base}\n"
    ).encode()


def _launcher_bytes(paths, *, legacy=False):
    pass_thread = (
        "" if legacy else ' ${CODEX_THREAD_ID+"CODEX_THREAD_ID=$CODEX_THREAD_ID"}'
    )
    bootstrap = (
        "\nimport sys\nsys.path.insert(0, sys.argv.pop(1))\n"
        "from aitm_usage.cli import main\nraise SystemExit(main())\n"
    )
    argv = shlex.join(
        [str(paths.python), "-I", "-S", "-B", "-c", bootstrap, str(paths.site)]
    )
    return f'#!/bin/sh\nexec /usr/bin/env -i LC_ALL=C PATH=/usr/bin:/bin{pass_thread} {argv} "$@"\n'.encode()


def _create_venv_files(paths):
    paths.environment.mkdir(mode=0o700, parents=True, exist_ok=True)
    (paths.environment / "bin").mkdir(mode=0o700)
    (paths.environment / "include" / "python3.13").mkdir(mode=0o700, parents=True)
    paths.site.mkdir(mode=0o700, parents=True)
    _write_private(paths.environment / "pyvenv.cfg", _config(paths.base))
    paths.python.symlink_to(paths.base)


def _seed_surface(paths, launcher):
    _create_venv_files(paths)
    _write_private(paths.executable, launcher, 0o700)
    for relative, payload in _FILES.items():
        destination = paths.site / relative
        destination.parent.mkdir(mode=0o700, exist_ok=True)
        _write_private(destination, payload)


@pytest.mark.parametrize(
    "change",
    [
        "none",
        "extra-entry",
        "extra-root-file",
        "extra-bin-entry",
        "extra-lib64-link",
        "python-file",
        "python-owner",
        "python-target",
        "config",
        "wheel-file",
        "mode",
    ],
)
def test_runtime_surface_requires_exact_tree_links_and_bytes(
    runtime_paths, monkeypatch, change
):
    paths = runtime_paths
    launcher = _launcher_bytes(paths)
    _seed_surface(paths, launcher)

    if change == "none":
        assert (
            install._inspect_surface(
                paths.executable, paths.base, _PYTHON_VERSION, paths.wheel, launcher
            )
            == paths.site
        )
        return
    if change.startswith("extra-"):
        if change == "extra-lib64-link":
            (paths.environment / "lib64").symlink_to("lib", target_is_directory=True)
        else:
            entry = {
                "extra-entry": paths.site / "hook.pth",
                "extra-root-file": paths.environment / "unexpected.txt",
                "extra-bin-entry": paths.executable.parent / "python3",
            }[change]
            _write_private(entry, b"unapproved runtime entry")
        message = "Unexpected installed runtime entry"
    elif change in {"python-file", "python-target", "python-owner"}:
        message = "Runtime Python link is not the pinned base interpreter"
        if change == "python-file":
            paths.python.unlink()
            _write_private(paths.python, _BASE_BYTES, 0o700)
        elif change == "python-target":
            paths.python.unlink()
            paths.python.symlink_to(paths.base.with_name("different-python"))
        else:
            original = install._filesystem.entry_info

            def stat_entry(parent, name):
                found = original(parent, name)
                if name == "python":
                    return SimpleNamespace(
                        st_mode=found.st_mode, st_uid=os.geteuid() + 1
                    )
                return found

            _observe_installer_filesystem(monkeypatch, entry_info=stat_entry)
    elif change == "mode":
        paths.executable.chmod(0o600)
        message = "Verified launcher is not executable"
    else:
        target = (
            paths.environment / "pyvenv.cfg"
            if change == "config"
            else paths.site / "aitm_usage" / "cli.py"
        )
        contents = target.read_bytes()
        _write_private(target, b"X" + contents[1:])
        message = "Installed runtime bytes differ from the approved wheel or launcher"

    with pytest.raises(install.InstallError, match=f"^{message}$"):
        install._inspect_surface(
            paths.executable, paths.base, _PYTHON_VERSION, paths.wheel, launcher
        )


@pytest.mark.parametrize(
    ("executable", "mode"), [(False, 0o600), (True, 0o700)], ids=["payload", "launcher"]
)
def test_runtime_write_is_exact_private_durable_and_no_replace(
    tmp_path, monkeypatch, executable, mode
):
    path = tmp_path.resolve() / "artifact"
    contents = b"binary payload\0\x80"
    sync = os.fsync
    synced = []

    def fsync(descriptor):
        info = os.fstat(descriptor)
        if stat.S_ISREG(info.st_mode):
            assert path.read_bytes() == contents, "sync preceded the payload flush"
        synced.append((stat.S_IFMT(info.st_mode), info.st_ino))
        sync(descriptor)

    filesystem = _observe_installer_filesystem(monkeypatch)
    filesystem.sync.side_effect = fsync

    install._write_runtime_file(path, contents, executable=executable)

    parent, name = filesystem.create_file_at.call_args.args
    fd = filesystem.writer.call_args.args[0]
    assert name == path.name
    write_operations = {"create_file_at", "writer", "enforce_file_mode", "sync"}
    assert [
        operation
        for operation in filesystem.method_calls
        if operation[0] in write_operations
        or operation == call.check_acl(fd, ancestor=False)
    ] == [
        call.create_file_at(parent, name, mode=mode),
        call.writer(fd),
        call.enforce_file_mode(fd, mode=mode),
        call.check_acl(fd, ancestor=False),
        call.sync(fd),
        call.sync(parent),
    ]
    assert path.read_bytes() == contents
    assert stat.S_IMODE(path.stat().st_mode) == mode
    assert synced == [
        (stat.S_IFREG, path.stat().st_ino),
        (stat.S_IFDIR, path.parent.stat().st_ino),
    ]
    with pytest.raises(FileExistsError):
        install._write_runtime_file(path, b"replacement", executable=executable)
    assert path.read_bytes() == contents
    assert len(synced) == 2


def _observation(paths, schema=_FINGERPRINTS, **overrides):
    return {
        "version": "7.8.9",
        "interpreter_version": "3.13.9",
        "interpreter": str(paths.python),
        "schema": schema,
        "packages": ["aitm-usage"],
        "witness_capable": True,
        "entry_points": [["console_scripts", "aitm-usage", "aitm_usage.cli:main"]],
        **overrides,
    }


def _runtime_probe(paths):
    return [str(paths.python), "-I", "-S", "-B", "-c", install._PROBE, str(paths.site)]


def _console_check(paths):
    return [str(paths.executable), "--version"]


def _assert_runtime(runtime, paths, *, witness_capable=True):
    assert (
        runtime.executable,
        runtime.version,
        runtime.wheel_sha256,
        runtime.interpreter_version,
        runtime.interpreter,
        runtime.witness_capable,
    ) == (
        paths.executable,
        _VERSION,
        paths.wheel.digest,
        _PYTHON_VERSION,
        paths.base,
        witness_capable,
    )


@pytest.mark.parametrize(
    ("schema_version", "fingerprints", "witness"),
    [
        pytest.param(1, _FINGERPRINTS[0], False, id="legacy"),
        pytest.param(2, _FINGERPRINTS[:2], True, id="monitor"),
        pytest.param(3, _FINGERPRINTS, True, id="delivery"),
    ],
)
def test_runtime_probe_accepts_exact_compatible_schema_and_console(
    runtime_paths, monkeypatch, schema_version, fingerprints, witness
):
    paths = runtime_paths
    launcher = _launcher_bytes(paths)
    _seed_surface(paths, launcher)
    probe, console = _runtime_probe(paths), _console_check(paths)
    observed = _observation(paths, fingerprints, witness_capable=witness)
    calls = _process_runner(
        monkeypatch,
        (probe, 120, (0, json.dumps(observed))),
        (console, 10, (0, "aitm-usage 7.8.9\n")),
    )

    runtime = install._probe_runtime(
        paths.executable,
        paths.base,
        _PYTHON_VERSION,
        paths.wheel,
        launcher,
        schema_version=schema_version,
    )

    _assert_runtime(runtime, paths, witness_capable=witness)
    assert calls == [probe, console]


@pytest.mark.parametrize(
    ("schema_version", "change", "value"),
    [
        pytest.param(3, None, [], id="non-object"),
        pytest.param(
            3,
            "schema",
            ((1095324757, 1, "0" * 64), *_FINGERPRINTS[1:]),
            id="schema-fingerprint",
        ),
        pytest.param(3, "schema", _FINGERPRINTS[:2], id="obsolete-schema"),
        pytest.param(True, "schema", _FINGERPRINTS[0], id="bool-schema"),
        pytest.param(4, "schema", _FINGERPRINTS, id="unknown-schema"),
        pytest.param(3, "version", "7.8.8", id="wheel-version"),
        pytest.param(3, "interpreter_version", "3.13.1", id="python-version"),
        pytest.param(3, "interpreter", "/other/bin/python", id="interpreter-path"),
        pytest.param(3, "packages", ["aitm-usage", "unexpected"], id="extra-package"),
        pytest.param(
            3,
            "entry_points",
            [["console_scripts", "aitm-usage", "aitm_usage.hook:run"]],
            id="wrong-entry",
        ),
        pytest.param(3, "witness_capable", 1, id="non-bool-witness"),
    ],
)
def test_runtime_probe_rejects_inconsistent_identity_before_console(
    runtime_paths, monkeypatch, schema_version, change, value
):
    paths = runtime_paths
    launcher = _launcher_bytes(paths)
    _seed_surface(paths, launcher)
    probe = _runtime_probe(paths)
    if change is None:
        observed = value
        message = "Invalid isolated runtime probe"
    else:
        observed = _observation(paths, **{change: value})
        message = "Installed environment identity or schema is incompatible"
    calls = _process_runner(monkeypatch, (probe, 120, (0, json.dumps(observed))))

    with pytest.raises(install.InstallError, match=f"^{message}$"):
        install._probe_runtime(
            paths.executable,
            paths.base,
            _PYTHON_VERSION,
            paths.wheel,
            launcher,
            schema_version=schema_version,
        )

    assert calls == [probe]


@pytest.mark.parametrize(
    "response",
    [(1, "aitm-usage 7.8.9\n"), (0, "aitm-usage 7.8.8\n")],
    ids=["failed", "wrong-version"],
)
def test_runtime_probe_requires_the_console_version(
    runtime_paths, monkeypatch, response
):
    paths = runtime_paths
    launcher = _launcher_bytes(paths)
    _seed_surface(paths, launcher)
    probe, console = _runtime_probe(paths), _console_check(paths)
    calls = _process_runner(
        monkeypatch,
        (probe, 120, (0, json.dumps(_observation(paths)))),
        (console, 10, response),
    )

    with pytest.raises(
        install.InstallError,
        match="^Installed console reports an unexpected package version$",
    ):
        install._probe_runtime(
            paths.executable,
            paths.base,
            _PYTHON_VERSION,
            paths.wheel,
            launcher,
            schema_version=3,
        )

    assert calls == [probe, console]


def _record(paths, launcher):
    return {
        "format": "isolated-pure-wheel-v1",
        "environment": _ENVIRONMENT,
        "interpreter": str(paths.base),
        "console_sha256": _digest(launcher),
        "interpreter_sha256": _digest(_BASE_BYTES),
    }


def _canonical(record):
    return json.dumps(record, sort_keys=True).encode()


def _retain_wheel(paths):
    paths.retained.parent.mkdir(mode=0o700, parents=True)
    _write_private(paths.retained, paths.wheel.data)


def _seed_installed(paths, launcher):
    paths.directory.mkdir(mode=0o700, parents=True)
    _retain_wheel(paths)
    _seed_surface(paths, launcher)
    _write_private(paths.receipt, _canonical(_record(paths, launcher)))


@pytest.mark.parametrize(
    ("change", "message"),
    [
        pytest.param(
            "missing", "Exact installed runtime receipt is missing", id="missing"
        ),
        pytest.param(
            "array", "Installed runtime requires explicit recovery", id="array"
        ),
        pytest.param(
            "extra-key", "Installed runtime requires explicit recovery", id="extra-key"
        ),
        pytest.param(
            "field-type",
            "Installed runtime requires explicit recovery",
            id="field-type",
        ),
        pytest.param(
            "format", "Installed runtime requires explicit recovery", id="format"
        ),
        pytest.param(
            "encoding", "Installed runtime requires explicit recovery", id="encoding"
        ),
        pytest.param(
            "environment", "Invalid installed runtime directory", id="environment"
        ),
        pytest.param(
            "pinned",
            "This wheel is already pinned to a different interpreter",
            id="pinned",
        ),
    ],
)
def test_read_runtime_refuses_invalid_receipts_before_reading_retained_wheel(
    runtime_paths, monkeypatch, change, message
):
    paths = runtime_paths
    paths.directory.mkdir(mode=0o700, parents=True)
    record = _record(paths, _launcher_bytes(paths))
    if change == "array":
        record = list(record)
    elif change == "extra-key":
        record["unverified"] = "extra"
    elif change == "field-type":
        record["console_sha256"] = 1
    elif change == "format":
        record["format"] = "unknown-runtime"
    elif change == "environment":
        record["environment"] = "../outside"
    raw = _canonical(record) + (b"\n" if change == "encoding" else b"")
    if change != "missing":
        _write_private(paths.receipt, raw)
    interpreter = paths.base.with_name("other-python") if change == "pinned" else None
    monkeypatch.setattr(install, "_wheel", _unexpected)

    with pytest.raises(install.InstallError, match=f"^{message}$"):
        install._read_runtime(paths.ledger, paths.directory, interpreter=interpreter)

    if change == "missing":
        assert not paths.receipt.exists()
    else:
        assert paths.receipt.read_bytes() == raw


@pytest.mark.parametrize(
    ("file", "change"),
    [
        pytest.param("executable", "missing", id="console-missing"),
        pytest.param("executable", "different", id="console-changed"),
        pytest.param("base", "missing", id="interpreter-missing"),
        pytest.param("base", "different", id="interpreter-changed"),
    ],
)
def test_read_runtime_refuses_changed_files_before_execution(
    runtime_paths, file, change
):
    paths = runtime_paths
    _seed_installed(paths, _launcher_bytes(paths))
    receipt = paths.receipt.read_bytes()
    path = getattr(paths, file)
    if change == "missing":
        path.unlink()
    else:
        initial = path.read_bytes()
        _write_private(path, b"X" + initial[1:], 0o700)

    with pytest.raises(install.InstallError, match="^Verified runtime files changed$"):
        install._read_runtime(paths.ledger, paths.directory)

    assert paths.receipt.read_bytes() == receipt
    assert paths.retained.read_bytes() == paths.wheel.data


def test_read_runtime_refuses_unrecognized_launcher_even_with_matching_digest(
    runtime_paths, monkeypatch
):
    paths = runtime_paths
    launcher = b"#!/bin/sh\nexit 1\n"
    _seed_installed(paths, launcher)
    base = _python_probe(paths.base)
    calls = _process_runner(monkeypatch, (base, 120, (0, "3.13.9")))

    with pytest.raises(
        install.InstallError, match="^Installed runtime has an unknown launcher$"
    ):
        install._read_runtime(paths.ledger, paths.directory)

    assert calls == [base]
    assert paths.executable.read_bytes() == launcher


@pytest.mark.parametrize("legacy", [False, True], ids=["thread-aware", "legacy"])
def test_read_runtime_accepts_exact_launcher_variants(
    runtime_paths, monkeypatch, legacy
):
    paths = runtime_paths
    launcher = _launcher_bytes(paths, legacy=legacy)
    _seed_installed(paths, launcher)
    base, probe, console = (
        _python_probe(paths.base),
        _runtime_probe(paths),
        _console_check(paths),
    )
    calls = _process_runner(
        monkeypatch,
        (base, 120, (0, "3.13.9")),
        (probe, 120, (0, json.dumps(_observation(paths)))),
        (console, 10, (0, "aitm-usage 7.8.9")),
    )

    runtime = install._read_runtime(paths.ledger, paths.directory)

    _assert_runtime(runtime, paths)
    assert calls == [base, probe, console]
    assert paths.executable.read_bytes() == launcher
    assert paths.receipt.read_bytes() == _canonical(_record(paths, launcher))


def _build_command(paths):
    return [
        str(paths.base),
        "-I",
        "-S",
        "-B",
        "-c",
        install._CREATE_VENV,
        str(paths.environment),
        _config(paths.base).decode(),
    ]


def _fixed_environment(monkeypatch):
    def nonce(length):
        assert length == 16
        return "b" * 32

    monkeypatch.setattr(install, "token_hex", nonce)


def test_prepare_reuses_verified_runtime_without_new_publication(
    runtime_paths, monkeypatch
):
    paths = runtime_paths
    launcher = _launcher_bytes(paths)
    _seed_installed(paths, launcher)
    base, probe, console = (
        _python_probe(paths.base),
        _runtime_probe(paths),
        _console_check(paths),
    )
    calls = _process_runner(
        monkeypatch,
        (base, 120, (0, "3.13.9")),
        (base, 120, (0, "3.13.9")),
        (probe, 120, (0, json.dumps(_observation(paths)))),
        (console, 10, (0, "aitm-usage 7.8.9")),
    )
    monkeypatch.setattr(install, "_publish", _unexpected)
    monkeypatch.setattr(install, "token_hex", _unexpected)

    runtime = install._prepare(paths.ledger, paths.wheel, paths.base)

    _assert_runtime(runtime, paths)
    assert calls == [base, base, probe, console]
    assert paths.retained.read_bytes() == paths.wheel.data
    assert paths.receipt.read_bytes() == _canonical(_record(paths, launcher))
    assert set(paths.directory.iterdir()) == {paths.environment, paths.receipt}


def test_prepare_refuses_retained_wheel_with_wrong_bytes(runtime_paths, monkeypatch):
    paths = runtime_paths
    _retain_wheel(paths)
    original = b"unapproved retained bytes"
    _write_private(paths.retained, original)
    base = _python_probe(paths.base)
    calls = _process_runner(monkeypatch, (base, 120, (0, "3.13.9")))
    monkeypatch.setattr(install, "_publish", _unexpected)

    with pytest.raises(
        install.InstallError,
        match="^Wheel digest does not match the approved artifact$",
    ):
        install._prepare(paths.ledger, paths.wheel, paths.base)

    assert calls == [base]
    assert paths.retained.read_bytes() == original
    assert not paths.directory.exists()


@pytest.mark.parametrize(
    "failure",
    [None, "build", "probe", "base-disappears", "publish"],
    ids=["published", "build", "probe", "base-disappears", "publish-race"],
)
def test_prepare_only_publishes_receipt_after_verification(
    runtime_paths, monkeypatch, failure
):
    paths = runtime_paths
    base, build = _python_probe(paths.base), _build_command(paths)
    probe, console = _runtime_probe(paths), _console_check(paths)
    launcher = _launcher_bytes(paths)
    _fixed_environment(monkeypatch)
    make_directory = Mock(wraps=install._filesystem.make_directory_at)
    _observe_installer_filesystem(monkeypatch, make_directory_at=make_directory)

    def create():
        (created,) = make_directory.call_args_list
        fd, name = created.args
        assert name == paths.environment.name
        assert os.path.samestat(os.fstat(fd), paths.directory.stat())
        assert paths.retained.read_bytes() == paths.wheel.data
        assert not paths.receipt.exists()
        if failure == "build":
            return SimpleNamespace(returncode=1, stdout="")
        _create_venv_files(paths)
        return SimpleNamespace(returncode=0, stdout="")

    def inspect():
        assert not paths.receipt.exists()
        assert paths.executable.read_bytes() == launcher
        assert {name: (paths.site / name).read_bytes() for name in _FILES} == _FILES
        observed = _observation(paths)
        if failure == "probe":
            observed["packages"].append("unexpected")
        return SimpleNamespace(returncode=0, stdout=json.dumps(observed))

    def check_console():
        assert not paths.receipt.exists()
        if failure == "base-disappears":
            paths.base.unlink()
        return SimpleNamespace(returncode=0, stdout="aitm-usage 7.8.9")

    expected = [(base, 120, (0, "3.13.9")), (build, 120, create)]
    if failure != "build":
        expected.append((probe, 120, inspect))
    if failure not in {"build", "probe"}:
        expected.append((console, 10, check_console))
    calls = _process_runner(monkeypatch, *expected)

    competing_record = b"competing runtime receipt"
    if failure == "publish":
        publish = install._publish

        def publish_after_race(parent, name, raw):
            if name == "runtime.json":
                assert parent.path == paths.directory
                assert raw == _canonical(_record(paths, launcher))
                _write_private(paths.receipt, competing_record)
            else:
                assert (parent.path, name, raw) == (
                    paths.retained.parent,
                    paths.retained.name,
                    paths.wheel.data,
                )
            return publish(parent, name, raw)

        monkeypatch.setattr(install, "_publish", publish_after_race)

    if failure is None:
        runtime = install._prepare(paths.ledger, paths.wheel, paths.base)
        _assert_runtime(runtime, paths)
        assert paths.receipt.read_bytes() == _canonical(_record(paths, launcher))
    else:
        message = {
            "build": "Pinned Python environment verification failed",
            "probe": "Installed environment identity or schema is incompatible",
            "base-disappears": "Base interpreter disappeared during preparation",
            "publish": "Version runtime was already published",
        }[failure]
        with pytest.raises(install.InstallError, match=f"^{message}$"):
            install._prepare(paths.ledger, paths.wheel, paths.base)
        if failure == "publish":
            assert paths.receipt.read_bytes() == competing_record
        else:
            assert not paths.receipt.exists()

    assert paths.retained.read_bytes() == paths.wheel.data
    assert stat.S_IMODE(paths.retained.stat().st_mode) == 0o600
    assert calls == [command for command, _, _ in expected]
    expected_entries = {paths.environment}
    if failure in {None, "publish"}:
        expected_entries.add(paths.receipt)
    assert set(paths.directory.iterdir()) == expected_entries
    assert set(paths.retained.parent.iterdir()) == {paths.retained}
    if failure == "build":
        assert not paths.executable.exists()
        assert not paths.site.exists()


@pytest.mark.parametrize("backed_up", [False, True], ids=["no-backup", "backup"])
def test_install_receipt_serializes_optional_backup_for_json(backed_up):
    key_id, manifest = "a" * 64, "b" * 64
    backup = BackupReceipt(_PROJECT, key_id, 3, 21, manifest) if backed_up else None
    receipt = install.InstallReceipt(
        str(_PROJECT), f"org.aitm.usage.{_PROJECT}", "installed", backup=backup
    )

    output = json.loads(json.dumps(receipt.as_dict()))

    assert output == {
        "project_id": str(_PROJECT),
        "label": f"org.aitm.usage.{_PROJECT}",
        "status": "installed",
        "version": None,
        "wheel_sha256": None,
        "interpreter_version": None,
        "heartbeat": None,
        "poll_interval_seconds": 15,
        "backup": {
            "project_id": str(_PROJECT),
            "key_id": key_id,
            "schema_version": 3,
            "sequence": 21,
            "manifest_sha256": manifest,
        }
        if backed_up
        else None,
        "backup_id": None,
        "producer_mode": None,
        "producer_pid": None,
        "producer_started": None,
    }
