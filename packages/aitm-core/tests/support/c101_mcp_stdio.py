"""Run the one C101 recovery tool over stdio with the installed Core wheel."""

import json
import sys
from contextlib import redirect_stdout

from aitm_core.cli.managed_catalog import MANAGED_OPERATIONS
from aitm_core.cli.managed_lifecycle import _installed_runtime, dispatch_managed

PROTOCOL_VERSION = "2025-06-18"
TOOL_NAME = "managed_pr_reconcile"
_OPERATION = "core.managed.pr.reconcile"


class _RpcError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


class _RecoveryServer:
    def __init__(self):
        self._initialized = False
        self._ready = False

    def respond(self, frame: bytes) -> dict | None:
        identity = None
        try:
            try:
                request = json.loads(frame.decode("utf-8"))
            except (UnicodeError, json.JSONDecodeError):
                raise _RpcError(-32700, "Invalid JSON.") from None
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                raise _RpcError(-32600, "Expected a JSON-RPC 2.0 message.")
            method = request.get("method")
            if not isinstance(method, str):
                raise _RpcError(-32600, "Expected a method name.")
            if "id" not in request:
                if method == "notifications/initialized" and self._initialized:
                    self._ready = True
                return None
            if type(request["id"]) not in (str, int):
                raise _RpcError(-32600, "Expected a string or integer request ID.")
            identity = request["id"]
            params = request.get("params", {})
            if not isinstance(params, dict):
                raise _RpcError(-32602, "Expected named parameters.")
            result = self._request(method, params)
        except _RpcError as error:
            return {
                "jsonrpc": "2.0",
                "id": identity,
                "error": {"code": error.code, "message": str(error)},
            }
        return {"jsonrpc": "2.0", "id": identity, "result": result}

    def _request(self, method: str, params: dict) -> dict:
        if method == "initialize":
            return self._initialize(params)
        if not self._ready:
            raise _RpcError(-32002, "Initialize the fixture before calling tools.")
        if method == "tools/list":
            if "cursor" in params:
                raise _RpcError(-32602, "The fixture has only one page of tools.")
            route = MANAGED_OPERATIONS[_OPERATION].describe()
            return {
                "tools": [
                    {
                        "name": TOOL_NAME,
                        "description": route.help,
                        "inputSchema": route.arguments,
                        "outputSchema": route.result,
                    }
                ]
            }
        if method == "tools/call":
            return self._call(params)
        raise _RpcError(-32601, "Unknown fixture method.")

    def _initialize(self, params: dict) -> dict:
        if self._initialized:
            raise _RpcError(-32600, "Fixture was already initialized.")
        client = params.get("clientInfo")
        if (
            not isinstance(params.get("protocolVersion"), str)
            or not isinstance(params.get("capabilities"), dict)
            or not isinstance(client, dict)
            or not all(isinstance(client.get(key), str) for key in ("name", "version"))
        ):
            raise _RpcError(-32602, "Incomplete initialize parameters.")
        self._initialized = True
        return {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "aitm-c101-fixture", "version": "1"},
        }

    @staticmethod
    def _call(params: dict) -> dict:
        if params.get("name") != TOOL_NAME:
            raise _RpcError(-32602, "Unknown fixture tool.")
        arguments = params.get("arguments", {})
        if not isinstance(arguments, dict):
            raise _RpcError(-32602, "Expected an arguments object.")
        with redirect_stdout(sys.stderr):
            outcome = dispatch_managed(
                _OPERATION, arguments, runtime=_installed_runtime()
            )
        serialized = outcome.model_dump_json(by_alias=True)
        return {
            "content": [{"type": "text", "text": serialized}],
            "structuredContent": json.loads(serialized),
            "isError": outcome.exit_code != 0,
        }


def main() -> None:
    server = _RecoveryServer()
    for frame in sys.stdin.buffer:
        reply = server.respond(frame)
        if reply is not None:
            print(json.dumps(reply, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
