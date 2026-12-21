"""Private, fixed in-memory routes. No working directory or request logging."""

import json
import secrets
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files

type Assets = dict[str, tuple[str, bytes]]


def assets() -> Assets:
    root = files("aitm_viewer").joinpath("static")
    result = {
        "": ("text/html", root.joinpath("index.html").read_bytes()),
        "style.css": ("text/css", root.joinpath("style.css").read_bytes()),
    }
    for resource in root.iterdir():
        if resource.name.endswith(".js"):
            result[resource.name] = ("text/javascript", resource.read_bytes())
    if "app.js" not in result:
        raise ValueError("Missing viewer assets")
    return result


def handler(token: str, port: int, routes: Assets, refresh_map=None):
    host = f"127.0.0.1:{port}"
    origin = f"http://{host}"

    class Viewer(BaseHTTPRequestHandler):
        prefix = f"/{token}/"

        @classmethod
        def admit(cls, path, hosts, origins):
            return (
                hosts == [host]
                and origins in ([], [origin])
                and path.startswith(cls.prefix)
                and path[len(cls.prefix) :] in routes
            )

        def log_message(self, *args):
            pass

        def do_GET(self):
            if not self.admit(
                self.path,
                self.headers.get_all("Host", []),
                self.headers.get_all("Origin", []),
            ) or self.headers.get("Sec-Fetch-Site") not in (
                None,
                "none",
                "same-origin",
            ):
                self.send_error(404)
                return
            route = self.path[len(self.prefix) :]
            mime, body = routes[route]
            if route == "dependencies.json" and refresh_map is not None:
                body = json.dumps(refresh_map(), allow_nan=False).encode()
            self.send_response(200)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

    return Viewer


def server(data: dict, static: Assets, refresh_map=None):
    routes = {
        **static,
        "data.json": (
            "application/json",
            json.dumps(data, sort_keys=True, allow_nan=False).encode(),
        ),
    }
    if refresh_map is not None:
        routes["dependencies.json"] = ("application/json", b"")
    http = ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)
    http.RequestHandlerClass = handler(
        secrets.token_urlsafe(32), http.server_port, routes, refresh_map
    )
    return http


def serve(data: dict, launch: bool):
    with server(data, assets()) as http:
        url = f"http://127.0.0.1:{http.server_port}{http.RequestHandlerClass.prefix}"
        print(url, flush=True)
        if launch:
            webbrowser.open(url)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
