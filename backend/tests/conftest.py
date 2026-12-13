"""Backend test setup, written by the pipeline (AGENTIC_SDLC_TEST_HARNESS).

The tests run against the app's own engine and models (the QA run points
DATABASE_URL at a throwaway SQLite file and sets TESTING=1). Every test starts
from the database as production has it after startup (tables, the app's seed,
sample rows for tables still empty); what a test writes is gone after it. Fixtures: client / test_client (TestClient with
startup), db / db_session / session (a session from the app's SessionLocal).
This file is rewritten on every pipeline run; fixtures the generated conftest
added are kept at the end.
"""

import importlib
import os
import signal
import sys
import threading
from pathlib import Path

if sys.platform.startswith("win"):
    _win_root = os.environ.get("SystemRoot") or os.environ.get("WINDIR") or r"C:\Windows"
    os.environ.setdefault("SystemRoot", _win_root)
    os.environ.setdefault("WINDIR", _win_root)
    _win_path = os.environ.get("PATH", "")
    _win_extra = []
    for _candidate in (_win_root, os.path.join(_win_root, "System32")):
        if _candidate and _candidate not in _win_path:
            _win_extra.append(_candidate)
    if _win_extra:
        os.environ["PATH"] = _win_path + (";" if _win_path else "") + ";".join(_win_extra)

_BACKEND = Path(__file__).resolve().parents[1]
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))
os.environ.setdefault("TESTING", "1")

import pytest  # noqa: E402

try:
    _main = importlib.import_module('app.main')
    app = _main.app
    _APP_ERROR = None
except Exception as _exc:  # every test that needs the app reports why
    _main, app, _APP_ERROR = None, None, _exc

Base = engine = SessionLocal = get_db = None
try:
    _db = importlib.import_module('app.database')
    Base = getattr(_db, "Base", None)
    engine = getattr(_db, 'engine', None)
    SessionLocal = getattr(_db, 'SessionLocal', None)
    get_db = getattr(_db, "get_db", None)
except Exception:  # no database module: the app-level fixtures still work
    pass
if Base is None and _main is not None:
    Base = getattr(_main, "Base", None)
if engine is None and _main is not None:
    engine = getattr(_main, "engine", None)

TestingSessionLocal = SessionLocal
test_engine = engine


def _require_app():
    if app is None:
        raise RuntimeError("app.main could not be imported: %r" % (_APP_ERROR,)) from _APP_ERROR
    return app


def _postgres_length_checks():
    """SQLite ignores VARCHAR(n); PostgreSQL refuses a longer value. Check it here too.

    A seed row or a request with a 60-character name in a String(50) column
    passes every SQLite test and then fails in the real database ("value too
    long for type character varying(50)"). The CHECK is named
    agentic_len_<table>_<column>, so a failure says which column.
    """
    from sqlalchemy import CheckConstraint, String

    for table in Base.metadata.tables.values():
        names = set(getattr(c, "name", None) for c in table.constraints)
        for column in table.columns:
            length = getattr(column.type, "length", None)
            if not isinstance(column.type, String) or not isinstance(length, int) or length <= 0:
                continue
            name = "agentic_len_%s_%s" % (table.name, column.name)
            if name in names:
                continue
            table.append_constraint(CheckConstraint('length("%s") <= %d' % (column.name, length), name=name))


def _fresh_tables():
    # Only ever on a throwaway SQLite database. CI may run these tests with the
    # real DATABASE_URL: tables there are never dropped.
    if Base is None or engine is None or getattr(engine.dialect, "name", "") != "sqlite":
        return
    try:
        _postgres_length_checks()
    except Exception:  # noqa: BLE001 — a check that cannot be added is only a missed warning
        pass
    try:
        engine.dispose()  # a pooled connection left in a transaction would block the drop
    except Exception:  # noqa: BLE001
        pass
    try:
        Base.metadata.drop_all(bind=engine)
    except Exception:  # noqa: BLE001 — a failed drop leaves old rows, not a broken run
        pass
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:  # noqa: BLE001 — the tests that need a table say which one
        pass


_TEST_TIMEOUT = int(os.environ.get("AGENTIC_TEST_TIMEOUT") or 0)


class _TestTimeout(Exception):
    pass


def _time_limited(phase):
    """Stop one stuck test (setup / call / teardown) instead of the whole run."""

    def wrapper(item):
        usable = (
            _TEST_TIMEOUT > 0
            and hasattr(signal, "SIGALRM")
            and threading.current_thread() is threading.main_thread()
        )
        if not usable:
            yield
            return

        running = [False]

        def _expired(_signum, _frame):
            if not running[0]:
                return  # never inside pytest's own hook code
            raise _TestTimeout(
                "%s took longer than %ss in %s: something waits (external call, remote host, "
                "endless loop) or computes too much" % (item.nodeid, _TEST_TIMEOUT, phase)
            )

        previous = signal.signal(signal.SIGALRM, _expired)
        signal.alarm(_TEST_TIMEOUT)
        running[0] = True
        try:
            yield
        finally:
            running[0] = False
            signal.alarm(0)
            signal.signal(signal.SIGALRM, previous)

    return pytest.hookimpl(hookwrapper=True)(wrapper)


pytest_runtest_setup = _time_limited("setup")
pytest_runtest_call = _time_limited("the test")
pytest_runtest_teardown = _time_limited("teardown")


def _sqlite_file():
    """The SQLite file the app uses, or None (other databases are never reset)."""
    if engine is None or getattr(engine.dialect, "name", "") != "sqlite":
        return None
    path = engine.url.database
    if not path or path == ":memory:" or str(path).startswith("file:"):
        return None
    return str(path)


def _copy_sqlite(source, target):
    import sqlite3

    src, dst = sqlite3.connect(source), sqlite3.connect(target)
    try:
        src.backup(dst)
    finally:
        dst.close()
        src.close()


_TEMPLATE = None


@pytest.fixture(scope="session", autouse=True)
def _agentic_startup_state(tmp_path_factory):
    """The database as production has it after startup, saved once.

    Tables, the app's own startup seed (run like in production, without
    TESTING) and the startup safety net for tables still empty. Tests written
    for a BRD with sample data expect those rows.
    """
    global _TEMPLATE
    db_file = _sqlite_file()
    if db_file is None or app is None:
        yield
        return
    _fresh_tables()
    testing = os.environ.pop("TESTING", None)
    try:
        from fastapi.testclient import TestClient

        with TestClient(app):
            pass
        fill = getattr(_main, "_agentic_fill_empty_tables", None)
        if callable(fill):
            fill()
    except Exception:  # noqa: BLE001 — a broken startup shows in the tests themselves
        pass
    finally:
        if testing is not None:
            os.environ["TESTING"] = testing
    engine.dispose()
    template = tmp_path_factory.mktemp("agentic_db") / "startup.db"
    _copy_sqlite(db_file, str(template))
    _TEMPLATE = str(template)
    yield


@pytest.fixture(autouse=True)
def _agentic_fresh_tables():
    """Every test starts from the startup state; what a test writes is gone after it."""
    db_file = _sqlite_file()
    if _TEMPLATE and db_file:
        engine.dispose()
        _copy_sqlite(_TEMPLATE, db_file)
    else:
        _fresh_tables()
    yield


def _client():
    from fastapi.testclient import TestClient

    with TestClient(_require_app()) as test_client:
        yield test_client


@pytest.fixture
def client():
    yield from _client()


@pytest.fixture
def test_client():
    yield from _client()


def _session():
    if SessionLocal is None:
        raise RuntimeError("the app has no SessionLocal session factory")
    db_session = SessionLocal()
    try:
        yield db_session
    finally:
        db_session.close()


@pytest.fixture
def db():
    yield from _session()


@pytest.fixture
def db_session():
    yield from _session()


@pytest.fixture
def session():
    yield from _session()


def override_get_db():
    yield from _session()
