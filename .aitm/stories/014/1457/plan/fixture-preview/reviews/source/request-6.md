Round 6/20 of the SAME #1457 source XPR. NO tools, shell, files, external access, delegation or tool requests. Codex author, Grok 4.7 High reviewer. The first request lacked a verdict. All 6 ordered chunks are exact concatenable bytes of full-1.diff for head cefec159c90944f6863cea0654e8423705509b17 against base 8620726aa297177c963ebdc5da6d9f9e75466b2d.
Transmission only. Retain part 5 of 6 for the final review. Reply only with ACK-5 and the last sentinel, without analysis or tools. Do not attempt verdict until all six parts have arrived and I explicitly request it.
BEGIN-5
diff --git a/tools/ci/github_transport.py b/tools/ci/github_transport.py
new file mode 100644
index 0000000000000000000000000000000000000000..672dc859e2ceef7f29a22ff10f66d8d21d8c568a
--- /dev/null
+++ b/tools/ci/github_transport.py
@@ -0,0 +1,610 @@
+"""Bounded GitHub transport with explicit repository operations."""
+
+import json
+import math
+import os
+import re
+import select
+import shutil
+import subprocess
+import time
+from collections.abc import Mapping
+from contextlib import ExitStack
+from pathlib import Path
+from tempfile import TemporaryFile
+from typing import NamedTuple, Protocol
+from urllib.parse import parse_qsl, unquote, urlsplit
+
+HOST = "github.com"
+API_HOST = f"api.{HOST}"
+_MAX_GITHUB_DATABASE_ID = (1 << 63) - 1
+PLANNING_RELAY_REPOSITORY = "kburson/aitm"
+PLANNING_RELAY_REPOSITORY_ID = 1450406435
+PLANNING_RELAY_REF = "refs/heads/planning"
+_PLANNING_RELAY_EVENT = b'{"event_type":"aitm-planning-dependencies-changed"}'
+REPOSITORY = re.compile(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+")
+QUERY = re.compile(r"(?:\s|#[^\n]*(?:\n|$))*(?:query\b|\{)")
+LINK_PARAMETER = re.compile(r'\s*;\s*([\w-]+)\s*=\s*(?:"([^"]*)"|([^;\s,]+))')
+
+
+class GitHubTransportError(RuntimeError):
+    def __init__(
+        self,
+        kind: str,
+        message: str,
+        status: int | None = None,
+        *,
+        returncode: int | None = None,
+    ):
+        super().__init__(message)
+        self.kind = kind
+        self.status = status
+        self.returncode = returncode
+
+
+class ProcessOutput(NamedTuple):
+    returncode: int
+    stdout: bytes
+
+
+class Runner(Protocol):
+    def __call__(
+        self,
+        argv: tuple[str, ...],
+        *,
+        body: bytes | None,
+        credentials: Mapping[str, str],
+        timeout: float,
+        limit: int,
+    ) -> ProcessOutput: ...
+
+
+def run_bounded(
+    argv: tuple[str, ...],
+    *,
+    body: bytes | None,
+    credentials: Mapping[str, str],
+    timeout: float,
+    limit: int,
+) -> ProcessOutput:
+    if os.name != "posix":
+        raise GitHubTransportError("unsupported", "GitHub runner requires POSIX pipes")
+    deadline = time.monotonic() + timeout
+    data = bytearray()
+    try:
+        with ExitStack() as stack:
+            stdin = subprocess.DEVNULL
+            if body is not None:
+                # A file avoids a deadlock between stdin and bounded stdout.
+                stdin = stack.enter_context(TemporaryFile())
+                stdin.write(body)
+                stdin.seek(0)
+            process = stack.enter_context(
+                subprocess.Popen(
+                    argv,
+                    stdin=stdin,
+                    stdout=subprocess.PIPE,
+                    stderr=subprocess.DEVNULL,
+                    env=credentials,
+                )
+            )
+            try:
+                while True:
+                    remaining = deadline - time.monotonic()
+                    if (
+                        remaining <= 0
+                        or not select.select([process.stdout], [], [], remaining)[0]
+                    ):
+                        raise GitHubTransportError(
+                            "timeout", "GitHub command timed out"
+                        )
+                    chunk = os.read(
+                        process.stdout.fileno(), min(65536, limit + 1 - len(data))
+                    )
+                    if not chunk:
+                        break
+                    data.extend(chunk)
+                    if len(data) > limit:
+                        raise GitHubTransportError(
+                            "byte-limit", "GitHub byte limit exceeded"
+                        )
+                code = process.wait(timeout=max(0, deadline - time.monotonic()))
+            finally:
+                if process.poll() is None:
+                    process.kill()
+    except subprocess.TimeoutExpired:
+        raise GitHubTransportError("timeout", "GitHub command timed out") from None
+    except OSError:
+        raise GitHubTransportError(
+            "command", "GitHub command could not start or read"
+        ) from None
+    return ProcessOutput(code, bytes(data))
+
+
+class Response(NamedTuple):
+    headers: dict[str, str]
+    body: bytes
+    status: int
+    returncode: int
+
+
+def _response(output: ProcessOutput, *, parse_graphql_errors: bool = False) -> Response:
+    boundary = re.search(rb"\r?\n\r?\n", output.stdout)
+    lines = (
+        output.stdout[: boundary.start()].decode("latin-1").splitlines()
+        if boundary
+        else []
+    )
+    status_line = (
+        re.fullmatch(r"HTTP/\d+(?:\.\d+)? (\d{3})(?: .*)?", lines[0]) if lines else None
+    )
+    if status_line is None:
+        if output.returncode:
+            raise GitHubTransportError("command", "GitHub command failed")
+        raise GitHubTransportError("invalid-response", "invalid HTTP response")
+    status = int(status_line[1])
+    headers = {}
+    for line in lines[1:]:
+        key, separator, value = line.partition(":")
+        if not separator or not key:
+            raise GitHubTransportError(
+                "invalid-response", "invalid HTTP response header"
+            )
+        key = key.lower()
+        value = value.strip()
+        headers[key] = f"{headers[key]}, {value}" if key in headers else value
+
+    if (
+        status == 429
+        or status == 403
+        and ("retry-after" in headers or headers.get("x-ratelimit-remaining") == "0")
+    ):
+        kind = "rate-limit"
+    elif status in {401, 403, 404}:
+        kind = {401: "authentication", 403: "authorization", 404: "not-found"}[status]
+    elif not 200 <= status < 300:
+        kind = "provider"
+    elif output.returncode and not (
+        parse_graphql_errors and status == 200 and output.returncode == 1
+    ):
+        kind = "command"
+    else:
+        return Response(
+            headers, output.stdout[boundary.end() :], status, output.returncode
+        )
+    raise GitHubTransportError(
+        kind,
+        f"GitHub {kind} failure (HTTP {status})",
+        status,
+        returncode=output.returncode,
+    )
+
+
+def _json(body: bytes) -> object:
+    def unique(pairs):
+        result = dict(pairs)
+        if len(result) != len(pairs):
+            raise ValueError("duplicate key")
+        return result
+
+    def reject(_constant):
+        raise ValueError("nonfinite number")
+
+    try:
+        return json.loads(body, object_pairs_hook=unique, parse_constant=reject)
+    except (UnicodeError, ValueError, RecursionError):
+        raise GitHubTransportError("invalid-response", "invalid GitHub JSON") from None
+
+
+def _unsafe_reference(value: str) -> bool:
+    return any(char in "\\# {}" or ord(char) < 32 or ord(char) == 127 for char in value)
+
+
+class GhTransport:
+    """A GitHub.com client bound to a selected binary, repository and token."""
+
+    def __init__(
+        self,
+        executable: str | Path,
+        repository: str,
+        token: str,
+        *,
+        repository_id: int | None = None,
+        runner: Runner = run_bounded,
+        timeout: float = 90,
+        max_bytes: int = 16 * 1024 * 1024,
+        max_pages: int = 20,
+    ):
+        if not Path(executable).is_absolute():
+            raise ValueError("GitHub CLI executable must have an absolute path")
+        if not REPOSITORY.fullmatch(repository) or repository.split("/")[1] in {
+            ".",
+            "..",
+        }:
+            raise ValueError("invalid GitHub repository")
+        if repository_id is not None and (
+            type(repository_id) is not int or repository_id <= 0
+        ):
+            raise ValueError("invalid GitHub repository ID")
+        if (
+            not token
+            or _unsafe_reference(token)
+            or any(char.isspace() for char in token)
+        ):
+            raise ValueError("GitHub credential must be explicitly supplied")
+        if (
+            not math.isfinite(timeout)
+            or timeout <= 0
+            or max_bytes <= 0
+            or max_pages <= 0
+        ):
+            raise ValueError("invalid GitHub transport limits")
+        self._executable = os.fspath(executable)
+        self._repository = repository
+        self._repository_id = repository_id
+        self._credentials = {
+            "GH_HOST": HOST,
+            "GH_PROMPT_DISABLED": "1",
+            "GH_TOKEN": token,
+        }
+        self._runner = runner
+        self._timeout = timeout
+        self._max_bytes = max_bytes
+        self._max_pages = max_pages
+
+    @classmethod
+    def from_cli(
+        cls,
+        repository: str,
+        *,
+        runner: Runner = run_bounded,
+        max_bytes: int = 16 * 1024 * 1024,
+    ) -> "GhTransport":
+        """Carry the current GitHub.com CLI authentication into bounded reads."""
+        command = shutil.which("gh")
+        if command is None:
+            raise GitHubTransportError("command", "GitHub CLI is unavailable")
+        executable = Path(command).absolute()
+        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
+        if not token:
+            output = run_bounded(
+                (str(executable), "auth", "token", "--hostname", HOST),
+                body=None,
+                credentials={**os.environ, "GH_HOST": HOST, "GH_PROMPT_DISABLED": "1"},
+                timeout=90,
+                limit=4096,
+            )
+            if output.returncode != 0:
+                raise GitHubTransportError(
+                    "authentication", "GitHub.com CLI credential is unavailable"
+                )
+            try:
+                token = output.stdout.decode("ascii").strip()
+            except UnicodeError:
+                raise GitHubTransportError(
+                    "authentication", "GitHub.com CLI credential is invalid"
+                ) from None
+        try:
+            return cls(
+                executable, repository, token, runner=runner, max_bytes=max_bytes
+            )
+        except ValueError:
+            raise GitHubTransportError(
+                "configuration", "invalid GitHub CLI configuration"
+            ) from None
+
+    def _endpoint(self, endpoint: str) -> str:
+        if endpoint:
+            try:
+                parsed = urlsplit(endpoint)
+            except ValueError:
+                raise GitHubTransportError(
+                    "invalid-endpoint", "invalid endpoint"
+                ) from None
+            decoded = unquote(parsed.path)
+            if (
+                _unsafe_reference(endpoint)
+                or parsed.scheme
+                or parsed.netloc
+                or decoded.startswith("/")
+                or "\\" in decoded
+                or set(decoded.split("/")) & {".", ".."}
+            ):
+                raise GitHubTransportError("invalid-endpoint", "invalid endpoint")
+        return f"repos/{self._repository}" + (f"/{endpoint}" if endpoint else "")
+
+    def _request(
+        self,
+        method: str,
+        endpoint: str,
+        deadline: float,
+        limit: int,
+        body: bytes | None = None,
+        *,
+        parse_graphql_errors: bool = False,
+    ) -> tuple[Response, int]:
+        if parse_graphql_errors and (method != "POST" or endpoint != "graphql"):
+            raise ValueError("Only GraphQL can return a structured command error")
+        timeout = deadline - time.monotonic()
+        if timeout <= 0:
+            raise GitHubTransportError("timeout", "GitHub command timed out")
+        if limit <= 0 or (body is not None and len(body) > limit):
+            raise GitHubTransportError("byte-limit", "GitHub byte limit exceeded")
+        options = ("--input", "-") if body is not None else ()
+        output = self._runner(
+            (
+                self._executable,
+                "api",
+                "--hostname",
+                HOST,
+                "--include",
+                "--method",
+                method,
+                *options,
+                "--",
+                endpoint,
+            ),
+            body=body,
+            credentials=self._credentials.copy(),
+            timeout=timeout,
+            limit=limit,
+        )
+        if len(output.stdout) > limit:
+            raise GitHubTransportError("byte-limit", "GitHub byte limit exceeded")
+        return (
+            _response(output, parse_graphql_errors=parse_graphql_errors),
+            len(output.stdout),
+        )
+
+    def rest(self, endpoint: str = "", *, max_body: int | None = None) -> bytes:
+        limit = self._max_bytes
+        if max_body is not None:
+            if max_body <= 0:
+                raise ValueError("invalid GitHub body limit")
+            # Bound the included HTTP headers as well as the binary body.
+            limit = min(limit, max_body + 65536)
+        response, _ = self._request(
+            "GET", self._endpoint(endpoint), time.monotonic() + self._timeout, limit
+        )
+        if max_body is not None and len(response.body) > max_body:
+            raise GitHubTransportError("byte-limit", "GitHub byte limit exceeded")
+        return response.body
+
+    def rest_pages(
+        self, endpoint: str = "", *, repository_id: int | None = None
+    ) -> tuple[object, ...]:
+        path = self._endpoint(endpoint)
+        initial = urlsplit(path)
+        page_path = initial.path
+        allowed_paths = {f"/{page_path}"}
+        if repository_id is None:
+            repository_id = self._repository_id
+        elif (
+            type(repository_id) is not int
+            or repository_id <= 0
+            or self._repository_id not in (None, repository_id)
+        ):
+            raise GitHubTransportError(
+                "pagination", "invalid GitHub pagination repository ID"
+            )
+        if repository_id is not None:
+            suffix = page_path.removeprefix(self._endpoint(""))
+            allowed_paths.add(f"/repositories/{repository_id}{suffix}")
+        filters, pages_requested = _pagination_query(initial.query)
+        if not pages_requested:
+            pages_requested = ["1"]
+        if len(pages_requested) != 1 or not re.fullmatch(
+            r"[1-9][0-9]{0,8}", pages_requested[0]
+        ):
+            raise GitHubTransportError("pagination", "invalid initial GitHub page")
+        page_number = int(pages_requested[0])
+        deadline = time.monotonic() + self._timeout
+        remaining = self._max_bytes
+        pages = []
+        for _ in range(self._max_pages):
+            response, size = self._request("GET", path, deadline, remaining)
+            remaining -= size
+            pages.append(_json(response.body))
+            links = _next_links(response.headers.get("link", ""))
+            if not links:
+                return tuple(pages)
+            page_number += 1
+            path = _next_page(links, page_path, allowed_paths, filters, page_number)
+        raise GitHubTransportError(
+            "pagination", "GitHub pagination page limit exceeded"
+        )
+
+    def dispatch_delivery_workflow(
+        self,
+        workflow_id: int,
+        ref: str,
+        nonce: str,
+        *,
+        candidate_commit: str,
+        candidate_tree: str,
+    ) -> int:
+        """Submit one delivery dispatch and require its repository-bound run details."""
+        if (
+            type(workflow_id) is not int
+            or not 0 < workflow_id <= _MAX_GITHUB_DATABASE_ID
+            or not isinstance(ref, str)
+            or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._/-]{0,254}", ref)
+            or ".." in ref
+            or ref.endswith(".")
+            or any(
+                not part or part.startswith(".") or part.endswith(".lock")
+                for part in ref.split("/")
+            )
+            or not isinstance(nonce, str)
+            or not re.fullmatch(r"[0-9a-f]{64}", nonce)
+            or any(
+                not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value)
+                for value in (candidate_commit, candidate_tree)
+            )
+        ):
+            raise GitHubTransportError(
+                "configuration", "invalid delivery workflow dispatch"
+            )
+        payload = json.dumps(
+            {
+                "ref": ref,
+                "inputs": {
+                    "dispatch_value": nonce,
+                    "candidate_commit": candidate_commit,
+                    "candidate_tree": candidate_tree,
+                },
+                "return_run_details": True,
+            }
+        ).encode()
+        receipt, _ = self._request(
+            "POST",
+            self._endpoint(f"actions/workflows/{workflow_id}/dispatches"),
+            time.monotonic() + self._timeout,
+            self._max_bytes,
+            payload,
+        )
+        if receipt.status != 200:
+            raise GitHubTransportError(
+                "invalid-response",
+                "delivery workflow dispatch did not return HTTP 200",
+                receipt.status,
+            )
+        details = _json(receipt.body)
+        run_id = details.get("workflow_run_id") if isinstance(details, dict) else None
+        if (
+            type(run_id) is not int
+            or not 0 < run_id <= _MAX_GITHUB_DATABASE_ID
+            or details.get("run_url")
+            != f"https://{API_HOST}/repos/{self._repository}/actions/runs/{run_id}"
+            or details.get("html_url")
+            != f"https://{HOST}/{self._repository}/actions/runs/{run_id}"
+        ):
+            raise GitHubTransportError(
+                "invalid-response", "invalid delivery workflow dispatch run details"
+            )
+        return run_id
+
+    def dispatch_planning_relay(self, source_ref: str) -> None:
+        """Send only the planning push notification after checking the target ID."""
+        if (
+            self._repository != PLANNING_RELAY_REPOSITORY
+            or self._repository_id != PLANNING_RELAY_REPOSITORY_ID
+            or source_ref != PLANNING_RELAY_REF
+        ):
+            raise GitHubTransportError("configuration", "invalid planning relay target")
+        deadline = time.monotonic() + self._timeout
+        identity, used = self._request(
+            "GET", self._endpoint(""), deadline, self._max_bytes
+        )
+        target = _json(identity.body)
+        if (
+            identity.status != 200
+            or not isinstance(target, dict)
+            or type(target.get("id")) is not int
+            or target["id"] != self._repository_id
+            or target.get("full_name") != self._repository
+        ):
+            raise GitHubTransportError(
+                "invalid-response", "planning relay repository identity disagrees"
+            )
+        receipt, _ = self._request(
+            "POST",
+            self._endpoint("dispatches"),
+            deadline,
+            self._max_bytes - used,
+            _PLANNING_RELAY_EVENT,
+        )
+        if receipt.status != 204 or receipt.body:
+            raise GitHubTransportError(
+                "invalid-response",
+                "planning relay dispatch did not return an empty HTTP 204",
+            )
+
+    def graphql(
+        self,
+        query: str,
+        variables: Mapping[str, object] | None = None,
+        *,
+        limit: int | None = None,
+    ) -> dict[str, object]:
+        if not QUERY.match(query):
+            raise GitHubTransportError("graphql", "expected a read-only GraphQL query")
+        payload = json.dumps(
+            {"query": query, "variables": dict(variables or {})}, allow_nan=False
+        )
+        response, _ = self._request(
+            "POST",
+            "graphql",
+            time.monotonic() + self._timeout,
+            self._max_bytes if limit is None else min(limit, self._max_bytes),
+            payload.encode(),
+        )
+        document = _json(response.body)
+        if (
+            not isinstance(document, dict)
+            or document.get("errors", []) != []
+            or not isinstance(document.get("data"), dict)
+        ):
+            raise GitHubTransportError(
+                "graphql", "GitHub GraphQL returned incomplete data"
+            )
+        return document["data"]
+
+
+def _next_links(header: str) -> list[str]:
+    if not header:
+        return []
+    links = []
+    for entry in re.split(r",\s*(?=<)", header.strip()):
+        target, separator, params = entry.partition(">")
+        if not separator or not target.startswith("<"):
+            raise GitHubTransportError("pagination", "invalid GitHub pagination link")
+        while params.strip():
+            parameter = LINK_PARAMETER.match(params)
+            if parameter is None:
+                raise GitHubTransportError(
+                    "pagination", "invalid GitHub pagination relation"
+                )
+            name, quoted, unquoted = parameter.groups()
+            value = quoted if quoted is not None else unquoted
+            if name.lower() == "rel" and "next" in value.lower().split():
+                links.append(target[1:])
+            params = params[parameter.end() :]
+    return links
+
+
+def _pagination_query(query: str) -> tuple[list[tuple[str, str]], list[str]]:
+    pairs = parse_qsl(query, keep_blank_values=True)
+    return (
+        sorted((key, value) for key, value in pairs if key != "page"),
+        [value for key, value in pairs if key == "page"],
+    )
+
+
+def _next_page(
+    links: list[str],
+    path: str,
+    allowed_paths: set[str],
+    filters: list[tuple[str, str]],
+    page_number: int,
+) -> str:
+    if len(links) != 1 or _unsafe_reference(links[0]):
+        raise GitHubTransportError("pagination", "invalid GitHub pagination link")
+    try:
+        target = urlsplit(links[0])
+    except ValueError:
+        raise GitHubTransportError(
+            "pagination", "invalid GitHub pagination link"
+        ) from None
+    target_filters, target_pages = _pagination_query(target.query)
+    if (
+        target.scheme != "https"
+        or target.netloc != API_HOST
+        or target.path not in allowed_paths
+        or target_filters != filters
+        or target_pages != [str(page_number)]
+    ):
+        raise GitHubTransportError(
+            "pagination", "GitHub pagination link changed target"
+        )
+    return f"{path}?{target.query}"
END-PART-5-cefec159c90944f6863cea0654e8423705509b17
