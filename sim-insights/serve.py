"""Sim Insights live server (standard library only).

Opens the Sim Insights page in your browser and keeps it live:
- serves the project read-only on this computer only (127.0.0.1)
- rebuilds the numbers only when a simulation, SCORM package, the catalog or git history changes
- pushes each update to the open page instantly (Server-Sent Events), so the page never polls
- shuts itself down about a minute after the last Sim Insights tab is closed

Start it with "Sim Insights.bat" (no console window) or: python serve.py
"""
import importlib, json, os, socket, sys, threading, time, urllib.request, webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402

PORTS = range(8765, 8776)  # first free one is used; another app may already hold 8765
URL = "http://127.0.0.1:%d/sim-insights/"
LOG = os.path.join(HERE, "server.log")


def note(msg):
    """pythonw has no console (sys.stderr is None), so problems go to server.log instead."""
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except OSError:
        pass
IDLE_EXIT = 75  # seconds with no open page before the server stops

lock = threading.Lock()
state = dict(sig=None, data=None, body=b"", version=0, clients=0, last_seen=time.time())


BUILD_PY = os.path.join(HERE, "build.py")
build_mtime = [os.stat(BUILD_PY).st_mtime_ns]


def fresh_build():
    """Reload build.py when it has been edited, so a server left running never serves
    data made by old code (that is how 'Inside the sim' went missing)."""
    global build
    try:
        m = os.stat(BUILD_PY).st_mtime_ns
        if m != build_mtime[0]:
            build = importlib.reload(build)
            build_mtime[0] = m
            note("build.py changed: reloaded")
    except Exception as e:  # a half-saved build.py: keep the old code until it loads
        note("build.py reload failed: %r" % e)
    return build


def refresh():
    """Rebuild if anything changed; returns True when there is a new version."""
    sig = fresh_build().signature() + "|build.py:%d" % build_mtime[0]
    if sig == state["sig"] and state["data"] is not None:
        return False
    with lock:
        if sig == state["sig"] and state["data"] is not None:
            return False
        data = build.build(quiet=True)  # also writes data.js as an offline snapshot
        state["version"] += 1
        data["live"] = True
        data["serverVersion"] = state["version"]
        state["data"] = data
        state["body"] = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        state["sig"] = sig
        return True


def watcher():
    while True:
        try:
            refresh()
        except Exception as e:  # keep serving the last good data
            note("rebuild failed: %r" % e)
        time.sleep(1.5)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=build.ROOT, **k)

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/sim-insights"):
            self.send_response(302); self.send_header("Location", "/sim-insights/"); self.end_headers(); return
        if path == "/api/ping":
            return self._send(b'{"app":"sim-insights"}', "application/json")
        if path == "/api/data":
            if state["data"] is None:
                refresh()
            return self._send(state["body"], "application/json; charset=utf-8")
        if path == "/api/events":
            return self._events()
        if path.startswith("/.git") or "/.git/" in path:
            self.send_error(404); return
        return super().do_GET()

    def _send(self, body, ctype):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _events(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        state["clients"] += 1
        seen, beat = state["version"], 0
        try:
            self.wfile.write(b"retry: 2000\n\n"); self.wfile.flush()
            while True:
                if state["version"] != seen:
                    seen = state["version"]
                    self.wfile.write(("event: update\ndata: %d\n\n" % seen).encode()); self.wfile.flush()
                beat += 1
                if beat >= 30:  # every ~15 s, keeps the connection open
                    beat = 0
                    self.wfile.write(b": keep-alive\n\n"); self.wfile.flush()
                time.sleep(0.5)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
            pass
        finally:
            state["clients"] -= 1
            state["last_seen"] = time.time()


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False  # on Windows "reuse" would let two servers share one port

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def handle_error(self, request, client_address):
        # a browser closing a tab mid-request is normal; anything else is logged, never printed
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            note("request error: %r" % (sys.exc_info()[1],))


def is_ours(port):
    """True when Sim Insights is already being served on this port."""
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/ping" % port, timeout=2) as r:
            return b"sim-insights" in r.read()
    except Exception:
        return False


def idle_guard(server):
    time.sleep(IDLE_EXIT)
    while True:
        if state["clients"] == 0 and time.time() - state["last_seen"] > IDLE_EXIT:
            server.shutdown(); return
        if state["clients"] > 0:
            state["last_seen"] = time.time()
        time.sleep(5)


def main():
    server = None
    for port in PORTS:
        try:
            server = Server(("127.0.0.1", port), Handler); break
        except OSError:  # taken: either Sim Insights is already open there, or another app has it
            if is_ours(port):
                if "--no-browser" not in sys.argv:
                    webbrowser.open(URL % port)
                return
    if server is None:
        note("no free port in %d-%d" % (PORTS[0], PORTS[-1])); return
    threading.Thread(target=watcher, daemon=True).start()
    threading.Thread(target=idle_guard, args=(server,), daemon=True).start()
    if "--no-browser" not in sys.argv:
        webbrowser.open(URL % port)
    server.serve_forever()


if __name__ == "__main__":
    main()
