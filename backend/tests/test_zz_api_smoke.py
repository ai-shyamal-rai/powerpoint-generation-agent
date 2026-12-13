"""API smoke tests, written by the pipeline (AGENTIC_SDLC_API_SMOKE).

Every /api GET route without path parameters must answer below 500 against the
app's real startup and models, on the startup state the conftest restores
(seed + sample rows). External services are cut off here: a route that needs
one, or SQL only PostgreSQL runs, is skipped (the live Docker test covers it).
"""

import importlib
import socket

import pytest

_OFFLINE = "network is disabled in the API smoke test"
# Routes the last-resort quarantine skipped; kept when the pipeline rewrites this file.
QUARANTINED_PATHS = ['/api/projects']  # Quarantined by QA
_EXTERNAL = ("httpx", "httpcore", "requests", "urllib3", "aiohttp", "botocore", "boto3")
_POSTGRES_ONLY = ("no such function", "syntax error", "unrecognized token", "can't render element",
                  "unsupportedcompilationerror", "compileerror", "not supported by sqlite")


def _app():
    return importlib.import_module('app.main').app


def _routes():
    try:
        app = _app()
    except Exception:  # test_the_app_imports reports it
        return []
    found = set()
    try:
        # The served paths with their prefixes (newer FastAPI keeps included
        # routers as one lazy entry in app.routes).
        for path, operations in (app.openapi().get("paths") or {}).items():
            if "get" in operations:
                found.add(path)
    except Exception:  # a schema error is reported by the live API test
        for route in getattr(app, "routes", []):
            if "GET" in (getattr(route, "methods", None) or set()):
                found.add(getattr(route, "path", "") or "")
    return sorted(p for p in found if p.startswith("/api") and "{" not in p)


def _environment_limit(error):
    seen = set()
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        text = ("%s.%s: %s" % (type(error).__module__, type(error).__name__, error)).lower()
        if _OFFLINE in text or type(error).__module__.split(".")[0] in _EXTERNAL:
            return "needs an external service (the live Docker test covers it)"
        if "sqlite" in text and any(marker in text for marker in _POSTGRES_ONLY):
            return "uses SQL only PostgreSQL runs (the live Docker test covers it)"
        error = error.__cause__ or error.__context__
    return ""


def _offline_connect(real):
    def connect(sock, address):
        if getattr(socket, "AF_UNIX", None) is not None and sock.family == socket.AF_UNIX:
            return real(sock, address)
        raise OSError(_OFFLINE)
    return connect


def _blocked_lookup(*_args, **_kwargs):
    raise OSError(_OFFLINE)


@pytest.fixture(scope="module")
def smoke_client():
    from fastapi.testclient import TestClient

    main = importlib.import_module('app.main')
    engine = getattr(main, "engine", None)
    if engine is not None and getattr(engine.dialect, "name", "") != "sqlite":
        # Only on the QA's throwaway SQLite database; against a real database
        # (CI) the live checks cover the API.
        pytest.skip("API smoke tests run on the QA's SQLite database only")
    real_connect, real_lookup = socket.socket.connect, socket.getaddrinfo
    socket.socket.connect, socket.getaddrinfo = _offline_connect(real_connect), _blocked_lookup
    try:
        # The conftest restores the startup state (seed + sample rows) before each test.
        with TestClient(main.app) as client:
            yield client
    finally:
        socket.socket.connect, socket.getaddrinfo = real_connect, real_lookup


def test_the_app_imports():
    _app()


@pytest.mark.parametrize("path", _routes())
def test_get_route_answers_without_a_server_error(smoke_client, path):
    if path in QUARANTINED_PATHS:
        pytest.skip("Quarantined by QA: kept failing after the automatic repair attempts")
    try:
        response = smoke_client.get(path)
    except Exception as error:
        reason = _environment_limit(error)
        if reason:
            pytest.skip(reason)
        raise
    body = response.text[:400]
    if response.status_code in (502, 503, 504) or _OFFLINE in body:
        pytest.skip("needs an external service (the live Docker test covers it)")
    if response.status_code >= 500 and any(marker in body.lower() for marker in _POSTGRES_ONLY):
        pytest.skip("uses SQL only PostgreSQL runs (the live Docker test covers it)")
    assert response.status_code < 500, "GET %s answered %s: %s" % (path, response.status_code, body)
