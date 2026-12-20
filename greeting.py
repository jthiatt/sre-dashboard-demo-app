"""The app's logic, kept apart from the HTTP server so it can be unit tested."""
from urllib.parse import parse_qs, urlsplit

MAX_DELAY_MS = 5000


def greet(name=None):
    name = (name or "").strip()
    return f"Hello, {name}!" if name else "Hello, world!"


def _query(path):
    return {k: v[0] for k, v in parse_qs(urlsplit(path).query).items()}


def route(path):
    """-> (status, body) for a request path.

    /order stands in for real work, for trying SLOs: ?fail=1 fails it (500), ?ms=N makes it take N ms (see delay_ms)."""
    p = urlsplit(path).path
    if p == "/healthz":
        return 200, "ok"
    if p == "/":
        return 200, greet(_query(path).get("name"))
    if p == "/order":
        return (500, "order failed (on purpose)") if _query(path).get("fail") == "1" else (200, "order placed")
    return 404, "not found"


def delay_ms(path):
    """How long /order?ms=N should take: N, capped at MAX_DELAY_MS; 0 for anything else."""
    if urlsplit(path).path != "/order":
        return 0
    try:
        return max(0, min(int(_query(path).get("ms", 0)), MAX_DELAY_MS))
    except ValueError:
        return 0
