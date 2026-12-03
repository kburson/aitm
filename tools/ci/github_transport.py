"""Bounded, read-only GitHub transport for repository tooling."""

import json
import math
import os
import re
import select
import subprocess
import time
from collections.abc import Mapping
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryFile
from typing import NamedTuple, Protocol
from urllib.parse import unquote, urlsplit

HOST = "github.com"
API_HOST = f"api.{HOST}"
REPOSITORY = re.compile(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+")
QUERY = re.compile(r"(?:\s|#[^\n]*(?:\n|$))*(?:query\b|\{)")
LINK_PARAMETER = re.compile(r'\s*;\s*([\w-]+)\s*=\s*(?:"([^"]*)"|([^;\s,]+))')


class GitHubTransportError(RuntimeError):
    def __init__(self, kind: str, message: str, status: int | None = None):
        super().__init__(message)
        self.kind = kind
        self.status = status


class ProcessOutput(NamedTuple):
    returncode: int
    stdout: bytes


class Runner(Protocol):
    def __call__(
        self,
        argv: tuple[str, ...],
        *,
        body: bytes | None,
        credentials: Mapping[str, str],
        timeout: float,
        limit: int,
    ) -> ProcessOutput: ...


def run_bounded(
    argv: tuple[str, ...],
    *,
    body: bytes | None,
    credentials: Mapping[str, str],
    timeout: float,
    limit: int,
) -> ProcessOutput:
    if os.name != "posix":
        raise GitHubTransportError("unsupported", "GitHub runner requires POSIX pipes")
    deadline = time.monotonic() + timeout
    data = bytearray()
    try:
        with ExitStack() as stack:
            stdin = subprocess.DEVNULL
            if body is not None:
                # A file avoids a deadlock between stdin and bounded stdout.
                stdin = stack.enter_context(TemporaryFile())
                stdin.write(body)
                stdin.seek(0)
            process = stack.enter_context(
                subprocess.Popen(
                    argv,
                    stdin=stdin,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    env=credentials,
                )
            )
            try:
                while True:
                    remaining = deadline - time.monotonic()
                    if (
                        remaining <= 0
                        or not select.select([process.stdout], [], [], remaining)[0]
                    ):
                        raise GitHubTransportError(
                            "timeout", "GitHub command timed out"
                        )
                    chunk = os.read(
                        process.stdout.fileno(), min(65536, limit + 1 - len(data))
                    )
                    if not chunk:
                        break
                    data.extend(chunk)
                    if len(data) > limit:
                        raise GitHubTransportError(
                            "byte-limit", "GitHub byte limit exceeded"
                        )
                code = process.wait(timeout=max(0, deadline - time.monotonic()))
            finally:
                if process.poll() is None:
                    process.kill()
    except subprocess.TimeoutExpired:
        raise GitHubTransportError("timeout", "GitHub command timed out") from None
    except OSError:
        raise GitHubTransportError(
            "command", "GitHub command could not start or read"
        ) from None
    return ProcessOutput(code, bytes(data))


class Response(NamedTuple):
    headers: dict[str, str]
    body: bytes


def _response(output: ProcessOutput) -> Response:
    boundary = re.search(rb"\r?\n\r?\n", output.stdout)
    lines = (
        output.stdout[: boundary.start()].decode("latin-1").splitlines()
        if boundary
        else []
    )
    status_line = (
        re.fullmatch(r"HTTP/\d+(?:\.\d+)? (\d{3})(?: .*)?", lines[0]) if lines else None
    )
    if status_line is None:
        if output.returncode:
            raise GitHubTransportError("command", "GitHub command failed")
        raise GitHubTransportError("invalid-response", "invalid HTTP response")
    status = int(status_line[1])
    headers = {}
    for line in lines[1:]:
        key, separator, value = line.partition(":")
        if not separator or not key:
            raise GitHubTransportError(
                "invalid-response", "invalid HTTP response header"
            )
        key = key.lower()
        value = value.strip()
        headers[key] = f"{headers[key]}, {value}" if key in headers else value

    if (
        status == 429
        or status == 403
        and ("retry-after" in headers or headers.get("x-ratelimit-remaining") == "0")
    ):
        kind = "rate-limit"
    elif status in {401, 403, 404}:
        kind = {401: "authentication", 403: "authorization", 404: "not-found"}[status]
    elif not 200 <= status < 300:
        kind = "provider"
    elif output.returncode:
        kind = "command"
    else:
        return Response(headers, output.stdout[boundary.end() :])
    raise GitHubTransportError(kind, f"GitHub {kind} failure (HTTP {status})", status)


def _json(body: bytes) -> object:
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate key")
        return result

    def reject(_constant):
        raise ValueError("nonfinite number")

    try:
        return json.loads(body, object_pairs_hook=unique, parse_constant=reject)
    except (UnicodeError, ValueError, RecursionError):
        raise GitHubTransportError("invalid-response", "invalid GitHub JSON") from None


def _unsafe_reference(value: str) -> bool:
    return any(char in "\\# {}" or ord(char) < 32 or ord(char) == 127 for char in value)


class GhTransport:
    """A GitHub.com client bound to a selected binary, repository and token."""

    def __init__(
        self,
        executable: str | Path,
        repository: str,
        token: str,
        *,
        repository_id: int | None = None,
        runner: Runner = run_bounded,
        timeout: float = 90,
        max_bytes: int = 16 * 1024 * 1024,
        max_pages: int = 20,
    ):
        if not Path(executable).is_absolute():
            raise ValueError("GitHub CLI executable must have an absolute path")
        if not REPOSITORY.fullmatch(repository) or repository.split("/")[1] in {
            ".",
            "..",
        }:
            raise ValueError("invalid GitHub repository")
        if repository_id is not None and (
            type(repository_id) is not int or repository_id <= 0
        ):
            raise ValueError("invalid GitHub repository ID")
        if (
            not token
            or _unsafe_reference(token)
            or any(char.isspace() for char in token)
        ):
            raise ValueError("GitHub credential must be explicitly supplied")
        if (
            not math.isfinite(timeout)
            or timeout <= 0
            or max_bytes <= 0
            or max_pages <= 0
        ):
            raise ValueError("invalid GitHub transport limits")
        self._executable = os.fspath(executable)
        self._repository = repository
        self._repository_id = repository_id
        self._credentials = {
            "GH_HOST": HOST,
            "GH_PROMPT_DISABLED": "1",
            "GH_TOKEN": token,
        }
        self._runner = runner
        self._timeout = timeout
        self._max_bytes = max_bytes
        self._max_pages = max_pages

    def _endpoint(self, endpoint: str) -> str:
        if endpoint:
            try:
                parsed = urlsplit(endpoint)
            except ValueError:
                raise GitHubTransportError(
                    "invalid-endpoint", "invalid endpoint"
                ) from None
            decoded = unquote(parsed.path)
            if (
                _unsafe_reference(endpoint)
                or parsed.scheme
                or parsed.netloc
                or decoded.startswith("/")
                or "\\" in decoded
                or set(decoded.split("/")) & {".", ".."}
            ):
                raise GitHubTransportError("invalid-endpoint", "invalid endpoint")
        return f"repos/{self._repository}" + (f"/{endpoint}" if endpoint else "")

    def _request(
        self,
        method: str,
        endpoint: str,
        deadline: float,
        limit: int,
        body: bytes | None = None,
    ) -> tuple[Response, int]:
        timeout = deadline - time.monotonic()
        if timeout <= 0:
            raise GitHubTransportError("timeout", "GitHub command timed out")
        if limit <= 0 or (body is not None and len(body) > limit):
            raise GitHubTransportError("byte-limit", "GitHub byte limit exceeded")
        options = ("--input", "-") if body is not None else ()
        output = self._runner(
            (
                self._executable,
                "api",
                "--hostname",
                HOST,
                "--include",
                "--method",
                method,
                *options,
                "--",
                endpoint,
            ),
            body=body,
            credentials=self._credentials.copy(),
            timeout=timeout,
            limit=limit,
        )
        if len(output.stdout) > limit:
            raise GitHubTransportError("byte-limit", "GitHub byte limit exceeded")
        return _response(output), len(output.stdout)

    def rest(self, endpoint: str = "") -> bytes:
        response, _ = self._request(
            "GET",
            self._endpoint(endpoint),
            time.monotonic() + self._timeout,
            self._max_bytes,
        )
        return response.body

    def rest_pages(self, endpoint: str = "") -> tuple[object, ...]:
        path = self._endpoint(endpoint)
        page_path = urlsplit(path).path
        allowed_paths = {f"/{page_path}"}
        if self._repository_id is not None:
            suffix = page_path.removeprefix(self._endpoint(""))
            allowed_paths.add(f"/repositories/{self._repository_id}{suffix}")
        deadline = time.monotonic() + self._timeout
        remaining = self._max_bytes
        seen = {path}
        pages = []
        for _ in range(self._max_pages):
            response, size = self._request("GET", path, deadline, remaining)
            remaining -= size
            pages.append(_json(response.body))
            links = _next_links(response.headers.get("link", ""))
            if not links:
                return tuple(pages)
            path = _next_page(links, page_path, allowed_paths, seen)
            seen.add(path)
        raise GitHubTransportError(
            "pagination", "GitHub pagination page limit exceeded"
        )

    def graphql(
        self, query: str, variables: Mapping[str, object] | None = None
    ) -> dict[str, object]:
        if not QUERY.match(query):
            raise GitHubTransportError("graphql", "expected a read-only GraphQL query")
        payload = json.dumps(
            {"query": query, "variables": dict(variables or {})}, allow_nan=False
        )
        response, _ = self._request(
            "POST",
            "graphql",
            time.monotonic() + self._timeout,
            self._max_bytes,
            payload.encode(),
        )
        document = _json(response.body)
        if (
            not isinstance(document, dict)
            or document.get("errors", []) != []
            or not isinstance(document.get("data"), dict)
        ):
            raise GitHubTransportError(
                "graphql", "GitHub GraphQL returned incomplete data"
            )
        return document["data"]


def _next_links(header: str) -> list[str]:
    if not header:
        return []
    links = []
    for entry in re.split(r",\s*(?=<)", header.strip()):
        target, separator, params = entry.partition(">")
        if not separator or not target.startswith("<"):
            raise GitHubTransportError("pagination", "invalid GitHub pagination link")
        while params.strip():
            parameter = LINK_PARAMETER.match(params)
            if parameter is None:
                raise GitHubTransportError(
                    "pagination", "invalid GitHub pagination relation"
                )
            name, quoted, unquoted = parameter.groups()
            value = quoted if quoted is not None else unquoted
            if name.lower() == "rel" and "next" in value.lower().split():
                links.append(target[1:])
            params = params[parameter.end() :]
    return links


def _next_page(
    links: list[str], path: str, allowed_paths: set[str], seen: set[str]
) -> str:
    if len(links) != 1 or _unsafe_reference(links[0]):
        raise GitHubTransportError("pagination", "invalid GitHub pagination link")
    try:
        target = urlsplit(links[0])
    except ValueError:
        raise GitHubTransportError(
            "pagination", "invalid GitHub pagination link"
        ) from None
    if (
        target.scheme != "https"
        or target.netloc != API_HOST
        or target.path not in allowed_paths
    ):
        raise GitHubTransportError(
            "pagination", "GitHub pagination link changed target"
        )
    result = path + (f"?{target.query}" if target.query else "")
    if result in seen:
        raise GitHubTransportError(
            "pagination", "GitHub pagination link repeats a page"
        )
    return result
