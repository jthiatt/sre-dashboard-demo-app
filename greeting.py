"""The app's logic, kept apart from the HTTP server so it can be unit tested."""


def greet(name=None):
    name = (name or "").strip()
    return f"Hello, {name}!" if name else "Hello, world!"


def route(path):
    """-> (status, body) for a request path."""
    if path == "/healthz":
        return 200, "ok"
    if path == "/" or path.startswith("/?"):
        query = dict(p.split("=", 1) for p in path.partition("?")[2].split("&") if "=" in p)
        return 200, greet(query.get("name"))
    return 404, "not found"
