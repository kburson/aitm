"""Qualify one reviewed private installation for a disconnected adoption read."""

import inspect
import io
import json
import os
import sys
from contextlib import redirect_stdout
from hashlib import sha256
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path
from zipfile import ZipFile

BUILD = "d948ddf54473c4339650adbe1e22c1791306191a"
PYTHON = "b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a"
LAUNCHER = "f430f746ca3a57eb562d7f2f73e23a18311894235505e17174d7d221b84bc7b4"
WHEELS = {
    "aitm_core-0.1.0-py3-none-any.whl": "8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14",
    "aitm_github-0.2.0-py3-none-any.whl": "a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa",
}
TIP = "1ceffa1bd4215a40455e4c72bb43c75fa1520b32"
RESULT = "b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb"
PORTS = ("draft_issuer", "plan_entry_issuer", "projection_reader")
FLAGS = ("-I", "-S", "-B", "-X", "pycache_prefix=/dev/null")


class Mismatch(ValueError):
    """Only fixed boundary names may appear in the public diagnostic."""


def require(condition, boundary):
    if not condition:
        raise Mismatch(boundary)


def check_isolation():
    flags = sys.flags
    require(
        flags.isolated
        and flags.no_site
        and flags.dont_write_bytecode
        and sys.pycache_prefix == "/dev/null"
        and sys.version_info[:3] == (3, 13, 9),
        "interpreter isolation",
    )


def verify_launcher(root):
    python = root / "bin/python"
    launcher = root / "bin/aitm"
    require(
        python.is_file()
        and os.access(python, os.X_OK)
        and sha256(python.read_bytes()).hexdigest() == PYTHON,
        "interpreter",
    )
    require(
        launcher.is_file()
        and launcher.resolve() == launcher
        and os.access(launcher, os.X_OK),
        "launcher",
    )
    raw = launcher.read_bytes()
    shebang, _, body = raw.partition(b"\n")
    require(
        shebang == b"#!" + os.fsencode(python) and sha256(body).hexdigest() == LAUNCHER,
        "launcher",
    )
    return sha256(raw).hexdigest()


def payload_files(directory):
    for path in directory.iterdir():
        require(not path.is_symlink(), "payload link")
        if path.is_dir():
            # check_isolation has already redirected all cache reads to /dev/null.
            if path.name != "__pycache__":
                yield from payload_files(path)
        else:
            require(path.is_file(), "payload type")
            yield path


def verify_packages(site, wheels):
    require(site.is_dir() and site.resolve() == site, "payload site")
    verified = set()
    for name, digest in WHEELS.items():
        wheel = wheels / name
        require(wheel.is_file() and not wheel.is_symlink(), "wheel")
        raw = wheel.read_bytes()
        require(sha256(raw).hexdigest() == digest, "wheel digest")
        package = name.split("-", 1)[0]
        root = site / package
        require(root.is_dir() and not root.is_symlink(), "payload root")
        with ZipFile(io.BytesIO(raw)) as archive:
            expected = {
                n
                for n in archive.namelist()
                if n.startswith(package + "/") and not n.endswith("/")
            }
            actual = {p.relative_to(site).as_posix() for p in payload_files(root)}
            require(expected and actual == expected, "payload inventory")
            for member in sorted(expected):
                require(
                    (site / member).read_bytes() == archive.read(member),
                    "payload bytes",
                )
        verified.update(expected)
    return verified


def check_origins(modules, site, verified):
    for name, module in modules.items():
        if name.partition(".")[0] not in ("aitm_core", "aitm_github"):
            continue
        stem = name.replace(".", "/")
        allowed = {stem + ".py", stem + "/__init__.py"} & verified
        require(
            getattr(module, "__file__", None) in {str(site / p) for p in allowed},
            "import origin",
        )


def check_ports(main):
    signature = inspect.signature(main)
    for name in PORTS:
        port = signature.parameters.get(name)
        require(
            port
            and port.kind in (port.KEYWORD_ONLY, port.POSITIONAL_OR_KEYWORD)
            and port.default is None,
            "interface " + name,
        )
    try:
        signature.bind()
    except TypeError as exc:
        raise Mismatch("interface defaults") from exc


def read_once(main):
    output = io.StringIO()
    saved = sys.argv
    try:
        sys.argv = [
            "aitm",
            "--json",
            "migrate",
            "v0",
            "--dry-run",
            "--tip",
            TIP,
            "--planning-branch",
            "planning",
            "--default-branch",
            "trunk",
        ]
        with redirect_stdout(output):
            code = main()
    finally:
        sys.argv = saved
    digest = sha256(output.getvalue().encode()).hexdigest()
    require(code == 0 and digest == RESULT, "read result")
    return digest


def dispatch(root, wheels, site, verified):
    python = root / "bin/python"
    if sys.executable != str(python):
        # The new interpreter repeats every check before loading any application code.
        os.execv(
            python,
            [
                str(python),
                *FLAGS,
                str(Path(__file__).resolve()),
                str(root),
                str(wheels),
                "--selected",
            ],
        )
    sys.path.append(str(site))
    imports = ("aitm_core", "aitm_github", "aitm_core.cli.app")
    for name in imports:
        spec = find_spec(name)
        member = name.replace(".", "/") + (
            ".py" if name.endswith(".app") else "/__init__.py"
        )
        require(
            spec and spec.origin == str(site / member) and member in verified,
            "import " + name,
        )
        import_module(name)
    main = sys.modules["aitm_core.cli.app"].main
    check_origins(sys.modules, site, verified)
    check_ports(main)
    result = read_once(main)
    check_origins(sys.modules, site, verified)
    return {"imports": imports, "interfaces": PORTS, "input": TIP, "result": result}


def qualify(root, wheels):
    check_isolation()
    for path in (root, wheels):
        require(
            path.is_absolute() and path.resolve() == path and path.is_dir(), "location"
        )
    launcher = verify_launcher(root)
    site = root / "lib/python3.13/site-packages"
    verified = verify_packages(site, wheels)
    return {
        "build": BUILD,
        "location": sha256(os.fsencode(root)).hexdigest(),
        "interpreter": PYTHON,
        "launcher": launcher,
        "wheels": WHEELS,
        **dispatch(root, wheels, site, verified),
    }


if __name__ == "__main__":
    boundary = "unavailable input"
    try:
        args = sys.argv[1:]
        require(
            len(args) == 2
            or (
                len(args) == 3
                and args[2] == "--selected"
                and sys.executable == str(Path(args[0]) / "bin/python")
            ),
            "invocation",
        )
        receipt = qualify(Path(args[0]), Path(args[1]))
    except Mismatch as exc:
        boundary = str(exc)
    except (
        OSError,
        RuntimeError,
        ImportError,
        ValueError,
        AttributeError,
        TypeError,
    ) as exc:
        boundary = type(exc).__name__
    else:
        print(json.dumps(receipt, sort_keys=True))
        raise SystemExit(0)
    print(json.dumps({"expected_build": BUILD, "mismatch": boundary}), file=sys.stderr)
    raise SystemExit(1)
