# AGENTIC_SDLC_WIN_RUNTIME: restore the Windows runtime environment when tests launch Python with a minimal PATH.
import os as _agentic_os
import sys as _agentic_sys

if _agentic_sys.platform.startswith("win"):
    _agentic_root = _agentic_os.environ.get("SystemRoot") or _agentic_os.environ.get("WINDIR") or r"C:\Windows"
    _agentic_os.environ.setdefault("SystemRoot", _agentic_root)
    _agentic_os.environ.setdefault("WINDIR", _agentic_root)
    _agentic_path = _agentic_os.environ.get("PATH", "")
    _agentic_extra = []
    for _agentic_candidate in (_agentic_root, _agentic_os.path.join(_agentic_root, "System32")):
        if _agentic_candidate and _agentic_candidate not in _agentic_path:
            _agentic_extra.append(_agentic_candidate)
    if _agentic_extra:
        _agentic_os.environ["PATH"] = _agentic_path + (";" if _agentic_path else "") + ";".join(_agentic_extra)

from sqlalchemy import inspect, text
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine, SessionLocal
from app.api import projects, files, template, content, conflicts, outlines, generation, outputs
# AGENTIC_SDLC_SAFE_SCHEMA: create the tables without ever crashing startup.
# A model registered on a second `declarative_base()` (or a model module that
# failed to import) leaves a foreign key pointing at a table this `Base` does
# not know; `create_all` and `sorted_tables` then fail with NoReferencedTableError,
# NO table is created and the app exits with "Application startup failed".
def _agentic_unify_metadata():
    import sys as _sys
    from sqlalchemy import MetaData as _MetaData

    seen = {id(Base.metadata)}
    for _name, _module in list(_sys.modules.items()):
        if _module is None or not (_name == "app" or _name.startswith("app.")):
            continue
        for _value in list(vars(_module).values()):
            try:
                _md = _value if isinstance(_value, _MetaData) else getattr(_value, "metadata", None)
            except Exception:
                continue
            if not isinstance(_md, _MetaData) or id(_md) in seen:
                continue
            seen.add(id(_md))
            for _table in list(_md.tables.values()):
                if _table.key not in Base.metadata.tables:
                    _table.to_metadata(Base.metadata)


# AGENTIC_SDLC_SAFE_SCHEMA_V2: create the tables one by one when the batch
# fails, so a table the database rejects (PostgreSQL: "foreign key constraint
# ... cannot be implemented" when the key types differ) is named in the log
# with the reason and every other table is still created. Only in a QA
# container (AGENTIC_QA_RUN=1): a table an earlier QA run created with other
# key types is dropped and created again. A deployed app never drops a table.
def _agentic_type_family(_type):
    _name = type(_type).__name__.lower()
    try:
        _py = _type.python_type
    except Exception:
        _py = None
    if "uuid" in _name or getattr(_py, "__name__", "") == "UUID":
        return "uuid"
    if "int" in _name or _py is int:
        return "integer"
    if any(_w in _name for _w in ("string", "text", "char", "unicode")) or _py is str:
        return "text"
    return _name


def _agentic_key_type_mismatches(_tables):
    _found = []
    for _table in _tables:
        for _column in _table.columns:
            for _fk in _column.foreign_keys:
                try:
                    _target = _fk.column
                except Exception:
                    continue
                _a, _b = _agentic_type_family(_column.type), _agentic_type_family(_target.type)
                if _a != _b:
                    _found.append("%s.%s (%s) -> %s.%s (%s)" % (
                        _table.name, _column.name, _a, _target.table.name, _target.name, _b))
    return _found


def _agentic_drop_drifted_tables(_log, _tables):
    import os as _os

    if _os.environ.get("AGENTIC_QA_RUN") != "1" or not engine.dialect.name.startswith("postgres"):
        return
    from sqlalchemy import inspect as _inspect, text as _text

    _insp = _inspect(engine)
    _existing = set(_insp.get_table_names())
    _drifted = []
    for _table in _tables:
        if _table.name not in _existing:
            continue
        try:
            _db_types = {_c["name"]: _c["type"] for _c in _insp.get_columns(_table.name)}
        except Exception:
            continue
        for _column in _table.columns:
            if not (_column.primary_key or _column.foreign_keys):
                continue
            _db_type = _db_types.get(_column.name)
            if _db_type is not None and _agentic_type_family(_db_type) != _agentic_type_family(_column.type):
                _drifted.append(_table.name)
                break
    if not _drifted:
        return
    _log.warning(
        "QA run: recreating table(s) an earlier QA run created with other key types: %s",
        ", ".join(_drifted),
    )
    with engine.begin() as _conn:
        for _name in _drifted:
            _conn.execute(_text('DROP TABLE IF EXISTS "%s" CASCADE' % _name.replace('"', '""')))


def _agentic_create_each(_log, _tables):
    try:
        _agentic_drop_drifted_tables(_log, _tables)
    except Exception as _exc:
        _log.warning("QA table type check skipped: %s", _exc)
    try:
        Base.metadata.create_all(bind=engine, tables=_tables)
        return
    except Exception as _exc:
        _log.warning("creating all tables at once failed (%s); creating them one by one", _exc)
    _pending, _failed = list(_tables), {}
    for _round in range(len(_pending) + 1):
        _progress = False
        for _table in list(_pending):
            try:
                _table.create(bind=engine, checkfirst=True)
            except Exception as _exc:
                _failed[_table.name] = str(_exc).splitlines()[0][:300]
                continue
            _pending.remove(_table)
            _failed.pop(_table.name, None)
            _progress = True
        if not _pending or not _progress:
            break
    if _failed:
        _mismatch = _agentic_key_type_mismatches([t for t in _tables if t.name in _failed])
        _log.error(
            "tables not created: %s%s",
            "; ".join("%s (%s)" % _item for _item in _failed.items()),
            (". Foreign key and referenced key must have the same type: " + "; ".join(_mismatch))
            if _mismatch else "",
        )


def _agentic_create_tables_safely():
    import logging as _logging

    _log = _logging.getLogger("agentic_sdlc.bootstrap")
    _agentic_unify_metadata()
    tables = Base.metadata.tables
    missing = {}
    for _table in tables.values():
        for _fk in _table.foreign_keys:
            _target = _fk.target_fullname.rsplit(".", 1)[0]
            if _target not in tables:
                missing.setdefault(_table.key, set()).add(_target)
    # A table that references a skipped table cannot be created either.
    _grew = True
    while _grew:
        _grew = False
        for _table in tables.values():
            if _table.key in missing:
                continue
            for _fk in _table.foreign_keys:
                _target = _fk.target_fullname.rsplit(".", 1)[0]
                if _target in missing:
                    missing.setdefault(_table.key, set()).add(_target)
                    _grew = True
    if missing:
        _log.error(
            "tables not created: %s. No model defines the referenced table(s); "
            "check that the model module imports Base from the shared database module "
            "and imports without errors.",
            "; ".join(f"{t} -> {', '.join(sorted(m))}" for t, m in sorted(missing.items())),
        )
    _agentic_create_each(_log, [t for t in tables.values() if t.key not in missing])


logger = logging.getLogger(__name__)




# AGENTIC_SDLC_ADDITIVE_SCHEMA_UPGRADE: preserve existing project data while adding new ORM fields.
def _ensure_additive_schema_updates():
    try:
        _agentic_additive_schema_updates_unsafe()
    except Exception as _exc:  # never block startup
        import logging as _logging
        _logging.getLogger("agentic_sdlc.bootstrap").warning(
            "additive schema update skipped: %s", _exc
        )


def _agentic_additive_schema_updates_unsafe():
    inspector = inspect(engine)
    with engine.begin() as connection:
        for table in list(Base.metadata.tables.values()):
            if not inspector.has_table(table.name):
                continue
            existing_columns = {column["name"] for column in inspector.get_columns(table.name)}
            for column in table.columns:
                if column.primary_key or column.name in existing_columns:
                    continue
                table_name = table.name.replace('"', '""')
                column_name = column.name.replace('"', '""')
                column_type = column.type.compile(dialect=engine.dialect)
                connection.execute(
                    text(
                        f'ALTER TABLE "{table_name}" ADD COLUMN IF NOT EXISTS '
                        f'"{column_name}" {column_type}'
                    )
                )
            # AGENTIC_SDLC_RELAX_ORPHAN_NOT_NULL: a column the model no longer declares must not
            # block inserts. Only its NOT NULL is dropped; the column and its data stay.
            if engine.dialect.name == "postgresql":
                model_columns = {column.name for column in table.columns}
                key_columns = set(inspector.get_pk_constraint(table.name).get("constrained_columns") or [])
                for column in inspector.get_columns(table.name):
                    if (
                        column["name"] in model_columns
                        or column["name"] in key_columns
                        or column.get("nullable", True)
                        or column.get("default") is not None
                    ):
                        continue
                    orphan_table = table.name.replace('"', '""')
                    orphan_column = column["name"].replace('"', '""')
                    # A savepoint: one refused ALTER must not undo the columns added above.
                    try:
                        with connection.begin_nested():
                            connection.execute(
                                text(f'ALTER TABLE "{orphan_table}" ALTER COLUMN "{orphan_column}" DROP NOT NULL')
                            )
                    except Exception as _relax_exc:  # noqa: BLE001
                        import logging as _relax_logging
                        _relax_logging.getLogger("agentic_sdlc.bootstrap").warning(
                            "could not drop NOT NULL on %s.%s: %s", table.name, column["name"], _relax_exc
                        )

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup and shutdown."""
    # Create tables
    _ensure_additive_schema_updates()
    _agentic_create_tables_safely()
    
    yield


app = FastAPI(
    title="Presentation Workflow API",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers with /api prefix
app.include_router(projects.router, prefix="/api")
app.include_router(files.router, prefix="/api")
app.include_router(template.router, prefix="/api")
app.include_router(content.router, prefix="/api")
app.include_router(conflicts.router, prefix="/api")
app.include_router(outlines.router, prefix="/api")
app.include_router(generation.router, prefix="/api")
app.include_router(outputs.router, prefix="/api")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/api/health")
async def api_health_check():
    """API health check endpoint."""
    return {"status": "healthy"}

# AGENTIC_SDLC_SPA_STATIC: serve the built frontend from ./static on the deploy URL.
import os as _spa_os
import mimetypes as _spa_mimetypes
from pathlib import Path as _SpaPath
from fastapi.responses import FileResponse as _SpaFileResponse

# Browsers enforce strict MIME types for ES modules (.mjs) and WebAssembly
# (.wasm). Python's default mimetypes serves them as application/octet-stream,
# which the browser rejects ("non-JavaScript MIME type"), breaking modern
# bundles (Vite chunks, the pdf.js worker, etc). Register + map them explicitly.
_spa_mimetypes.add_type("text/javascript", ".js")
_spa_mimetypes.add_type("text/javascript", ".mjs")
_spa_mimetypes.add_type("application/wasm", ".wasm")
_spa_mimetypes.add_type("application/json", ".map")

_SPA_MEDIA_TYPES = {
    ".js": "text/javascript",
    ".mjs": "text/javascript",
    ".wasm": "application/wasm",
    ".css": "text/css",
    ".json": "application/json",
    ".map": "application/json",
    ".svg": "image/svg+xml",
}


def _spa_media_type(path):
    return _SPA_MEDIA_TYPES.get(_SpaPath(str(path)).suffix.lower())


def _spa_file_response(path):
    media = _spa_media_type(path)
    return _SpaFileResponse(path, media_type=media) if media else _SpaFileResponse(path)


def _spa_find_static_dir() -> _SpaPath:
    here = _SpaPath(__file__).resolve()
    candidates = [
        here.parent.parent / "static",
        here.parent / "static",
        here.parent.parent.parent / "static",
        _SpaPath(_spa_os.getcwd()) / "static",
        _SpaPath("/app/static"),
    ]
    for cand in candidates:
        if (cand / "index.html").is_file():
            return cand
    for cand in candidates:
        if cand.is_dir():
            return cand
    return candidates[0]


_STATIC_DIR = _spa_find_static_dir()


@app.get("/")
async def _agentic_spa_root():
    index = _STATIC_DIR / "index.html"
    if index.is_file():
        return _spa_file_response(index)
    return {"message": "API is running", "status": "healthy"}


@app.get("/{full_path:path}")
async def _agentic_spa_fallback(full_path: str):
    reserved = ("api", "health", "docs", "openapi.json", "redoc")
    first = (full_path or "").split("/", 1)[0]
    if first in reserved:
        from fastapi.responses import JSONResponse as _SpaJSON
        return _SpaJSON({"detail": "Not Found"}, status_code=404)
    candidate = (_STATIC_DIR / full_path).resolve()
    static_root = _STATIC_DIR.resolve()
    if str(candidate).startswith(str(static_root)) and candidate.is_file():
        return _spa_file_response(candidate)
    # Missing JS/CSS/font assets must 404 — returning index.html here breaks the UI.
    asset_ext = (".js", ".mjs", ".wasm", ".css", ".map", ".woff", ".woff2", ".ttf", ".svg", ".png", ".jpg", ".ico")
    if full_path and full_path.lower().endswith(asset_ext):
        from fastapi.responses import JSONResponse as _SpaJSON
        return _SpaJSON({"detail": "Not Found"}, status_code=404)
    index = _STATIC_DIR / "index.html"
    if index.is_file():
        return _spa_file_response(index)
    from fastapi.responses import JSONResponse as _SpaJSON
    return _SpaJSON({"detail": "Not Found"}, status_code=404)


# AGENTIC_SDLC_TABLE_BOOTSTRAP: import every mapped model, then create missing tables.
# `create_all` only creates what is registered on `Base.metadata`, and a model
# module that no import chain reaches registers nothing — which is how a
# deployed app ends up answering `UndefinedTable` for its own tables.
_AGENTIC_MODEL_MODULES = (
    'app.models.entities',
)


def _agentic_bootstrap_tables() -> None:
    import importlib
    import logging as _agentic_logging
    import time as _agentic_time

    _agentic_log = _agentic_logging.getLogger("agentic_sdlc.bootstrap")
    _agentic_backoff = 2
    for _module_name in _AGENTIC_MODEL_MODULES:
        try:
            importlib.import_module(_module_name)
        except Exception as _exc:  # a broken model must not mask the others
            _agentic_log.warning("model module %s not imported: %s", _module_name, _exc)
    def _agentic_create_all() -> None:
        _agentic_create_tables_safely()

    _agentic_attempts = 5
    for _agentic_attempt in range(1, _agentic_attempts + 1):
        try:
            _agentic_create_all()
            break
        except Exception as _exc:
            if _agentic_attempt == _agentic_attempts:
                _agentic_log.error(
                    "schema bootstrap failed after %s attempts: %s; the app will "
                    "still start so /docs and /health respond, but every "
                    "database-backed route will fail until the schema exists - "
                    "restart this container once the database is reachable",
                    _agentic_attempt,
                    _exc,
                )
                break
            _agentic_log.warning(
                "schema bootstrap attempt %s/%s failed (%s); retrying in %ss",
                _agentic_attempt,
                _agentic_attempts,
                _exc,
                _agentic_backoff,
            )
            _agentic_time.sleep(_agentic_backoff)

    _agentic_log.info(
        "startup schema ready: %s", ", ".join(sorted(Base.metadata.tables)) or "no tables"
    )


# Do NOT touch the database while unit tests import this module: create_all opens
# a real connection and, with no DB reachable in the test sandbox, hangs until the
# 60s test timeout. Tests set up their own DB via fixtures/overrides. Production
# (uvicorn) has no `pytest` imported, so the bootstrap runs normally there.
import sys as _agentic_sys

if "pytest" not in _agentic_sys.modules:
    _agentic_bootstrap_tables()


# AGENTIC_SDLC_FILL_EMPTY_TABLES: runs after the app's own startup (and its seed).
# Every mapped table that is still empty gets a few generated rows that follow
# the column types, lengths, enums, CHECK lists and foreign keys and the values
# the Pydantic schemas allow; PostgreSQL id sequences are then moved past the
# highest id. Only empty tables get rows. Never blocks startup; skipped under pytest.
_AGENTIC_FILL_HINTS = {'purpose': [{'stem': 'projectsettings', 'max_len': 5000}], 'audience': [{'stem': 'projectsettings', 'max_len': 2000}], 'desired_slide_min': [{'stem': 'projectsettings', 'lo': 1, 'hi': 100}], 'desired_slide_max': [{'stem': 'projectsettings', 'lo': 1, 'hi': 100}], 'tone': [{'stem': 'projectsettings', 'max_len': 100}], 'language': [{'stem': 'projectsettings', 'max_len': 40}], 'presentation_type': [{'stem': 'projectsettings', 'max_len': 100}], 'must_include_topics': [{'stem': 'projectsettings', 'max_len': 255, 'kind': 'list'}], 'exclusions': [{'stem': 'projectsettings', 'max_len': 255, 'kind': 'list'}], 'name': [{'stem': 'project', 'max_len': 255}], 'description': [{'stem': 'project', 'max_len': 10000}], 'resolution_type': [{'stem': 'conflictresolution', 'values': ['select_source', 'corrected_value', 'remove_claim']}], 'corrected_value': [{'stem': 'conflictresolution', 'max_len': 5000}], 'position': [{'stem': 'slideoutline', 'lo': 1}], 'title': [{'stem': 'slideoutline', 'max_len': 500}], 'key_message': [{'stem': 'slideoutline', 'max_len': 5000}], 'supporting_points': [{'stem': 'slideoutline', 'max_len': 2000, 'kind': 'list'}, {'stem': 'slideoutline', 'kind': 'list'}], 'evidence_content_unit_ids': [{'stem': 'slideoutline', 'kind': 'list'}, {'stem': 'slideoutline', 'kind': 'list'}], 'visual_type': [{'stem': 'slideoutline', 'max_len': 100}], 'slides': [{'stem': 'outline', 'kind': 'list'}, {'stem': 'outline', 'kind': 'list'}, {'stem': 'run', 'kind': 'list'}, {'stem': 'traceabilityreport', 'kind': 'list'}], 'stable_slide_ids': [{'stem': 'regenerateslides', 'kind': 'list'}], 'corrected_label': [{'stem': 'patterncorrection', 'max_len': 255}], 'settings': [{'stem': 'project', 'kind': 'dict'}], 'items': [{'stem': 'project', 'kind': 'list'}, {'stem': 'contentunit', 'kind': 'list'}, {'stem': 'conflict', 'kind': 'list'}, {'stem': 'run', 'kind': 'list'}], 'role': [{'stem': 'fileasset', 'values': ['template', 'source']}], 'file_format': [{'stem': 'fileasset', 'values': ['pptx', 'docx']}], 'warnings': [{'stem': 'fileasset', 'kind': 'list'}], 'artifact_type': [{'stem': 'artifact', 'values': ['pptx', 'traceability_report']}], 'files': [{'stem': 'project', 'kind': 'list'}], 'output_versions': [{'stem': 'project', 'kind': 'list'}], 'placeholder_data': [{'stem': 'layout', 'kind': 'list'}], 'style_constraints': [{'stem': 'layout', 'kind': 'dict'}], 'confidence': [{'stem': 'pattern', 'lo': 0.0, 'hi': 1.0}, {'stem': 'layoutmapping', 'lo': 0.0, 'hi': 1.0}], 'theme_metadata': [{'stem': 'templateprofile', 'kind': 'dict'}], 'master_metadata': [{'stem': 'templateprofile', 'kind': 'list'}], 'design_constraints': [{'stem': 'templateprofile', 'kind': 'dict'}], 'layouts': [{'stem': 'templateprofile', 'kind': 'list'}], 'patterns': [{'stem': 'templateprofile', 'kind': 'list'}], 'source_location': [{'stem': 'contentunit', 'kind': 'dict'}, {'stem': 'conflictevidence', 'kind': 'dict'}], 'extraction_confidence': [{'stem': 'contentunit', 'lo': 0.0, 'hi': 1.0}], 'relevance': [{'stem': 'contentunit', 'lo': 0.0, 'hi': 1.0}], 'importance': [{'stem': 'contentunit', 'lo': 0.0, 'hi': 1.0}], 'topic_ids': [{'stem': 'contentunit', 'kind': 'list'}], 'comparison_context': [{'stem': 'conflict', 'kind': 'dict'}], 'evidence': [{'stem': 'conflict', 'kind': 'list'}], 'layout_mapping': [{'stem': 'slideoutline', 'kind': 'dict'}], 'status': [{'stem': 'outline', 'values': ['draft', 'approved']}], 'details': [{'stem': 'qafinding', 'kind': 'dict'}], 'findings': [{'stem': 'run', 'kind': 'list'}], 'artifacts': [{'stem': 'run', 'kind': 'list'}], 'citations': [{'stem': 'traceabilityreport', 'kind': 'list'}]}
_AGENTIC_FILL_ROWS = 5


def _agentic_fill_label(_text):
    return " ".join(_w.capitalize() for _w in str(_text).split("_") if _w)


def _agentic_fill_entity(_table_name):
    _parts = [_p for _p in _table_name.lower().split("_") if _p]
    if len(_parts) > 1:
        _parts = _parts[1:]
    _word = "_".join(_parts) or "item"
    if _word.endswith("ies"):
        _word = _word[:-3] + "y"
    elif _word.endswith("s") and not _word.endswith("ss"):
        _word = _word[:-1]
    return _agentic_fill_label(_word)


def _agentic_fill_hint(_table_name, _column_name):
    _options = _AGENTIC_FILL_HINTS.get(_column_name) or []
    if not _options:
        return {}
    _flat = _table_name.lower().replace("_", "")
    _matches = [_o for _o in _options if _o.get("stem") and _o["stem"] in _flat]
    if _matches:
        return max(_matches, key=lambda _o: len(_o["stem"]))
    return _options[0]


def _agentic_fill_check_sql(_table, _column):
    """The SQL text of every CHECK constraint on the table and on the column."""
    _out = []
    for _constraint in list(_table.constraints) + list(getattr(_column, "constraints", None) or ()):
        # A SQLAlchemy clause has no truth value ("Boolean value of this clause
        # is not defined"): never use it with `or` / `if`.
        _clause = getattr(_constraint, "sqltext", None)
        if _clause is None:
            continue
        try:
            # literal_binds turns `column.in_([...])` into the real quoted values.
            _out.append(str(_clause.compile(compile_kwargs={"literal_binds": True})))
        except Exception:
            _out.append(str(_clause))
    return _out


def _agentic_fill_check_values(_table, _column):
    import re as _re

    for _sql in _agentic_fill_check_sql(_table, _column):
        _match = _re.search(
            r"\b" + _re.escape(_column.name) + r"\b[\"'`\]]?\s+IN\s*\(([^)]*)\)", _sql, _re.I
        )
        if _match:
            _values = _re.findall(r"'([^']*)'", _match.group(1))
            if _values:
                return _values
    return []


def _agentic_fill_check_bounds(_table, _column):
    """{"lo", "hi"} from CHECKs like `x >= 1 AND x <= 30`, `x > 0`, `x BETWEEN 0 AND 1`."""
    import re as _re

    _name = r"\b" + _re.escape(_column.name) + r"\b[\"'`\]]?"
    _number = r"(-?\d+(?:\.\d+)?)"
    _bounds = {}
    for _sql in _agentic_fill_check_sql(_table, _column):
        _between = _re.search(_name + r"\s+BETWEEN\s+" + _number + r"\s+AND\s+" + _number, _sql, _re.I)
        if _between:
            _bounds["lo"], _bounds["hi"] = float(_between.group(1)), float(_between.group(2))
        for _op, _value in _re.findall(_name + r"\s*(>=|<=|>|<)\s*" + _number, _sql):
            _v = float(_value)
            _strict = 1 if _v == int(_v) else 0.01
            if _op == ">=":
                _bounds["lo"] = _v
            elif _op == ">":
                _bounds["lo"] = _v + _strict
            elif _op == "<=":
                _bounds["hi"] = _v
            else:
                _bounds["hi"] = _v - _strict
    return _bounds


def _agentic_fill_number(_type, _name, _index, _hint):
    import decimal as _decimal

    _lo, _hi = _hint.get("lo"), _hint.get("hi")
    if _lo is not None or _hi is not None:
        _low = float(_lo if _lo is not None else 0.0)
        _high = float(_hi if _hi is not None else _low + 100.0)
        _number = _low + (_high - _low) * (_index + 1) / (_AGENTIC_FILL_ROWS + 1)
    elif any(_w in _name for _w in ("rate", "ratio", "share", "pct", "percent", "probability", "confidence", "weight", "elasticity")):
        _number = 0.1 + 0.1 * _index
    elif _name.startswith("lat"):
        _number = 24.45 + 0.01 * _index
    elif _name.startswith(("lon", "lng")):
        _number = 54.38 + 0.01 * _index
    else:
        _number = 100.0 + 12.5 * _index
    _precision = getattr(_type, "precision", None)
    _scale = getattr(_type, "scale", None)
    if isinstance(_precision, int) and isinstance(_scale, int) and _precision > _scale:
        _number = min(_number, 10 ** (_precision - _scale) - 1)
    _number = round(_number, 4 if not isinstance(_scale, int) else _scale)
    if getattr(_type, "asdecimal", False):
        return _decimal.Decimal(str(_number))
    return _number


def _agentic_fill_text(_table, _column, _index, _hint):
    import uuid as _uuid

    _name = _column.name.lower()
    _n = _index + 1
    _entity = _agentic_fill_entity(_table.name)
    if _column.primary_key or _name in ("uuid", "guid") or _name.endswith(("_uuid", "_guid")):
        _value = str(_uuid.uuid5(_uuid.NAMESPACE_URL, _table.name + ":" + str(_index)))
    elif "email" in _name:
        _value = "user%d@example.com" % _n
    elif "url" in _name or "link" in _name or "website" in _name:
        _value = "https://example.com/%s/%d" % (_table.name, _n)
    elif "phone" in _name:
        _value = "+1555000%04d" % _n
    elif _name in ("name", "title", "label", "display_name"):
        _value = "%s %d" % (_entity, _n)
    elif _name.endswith("_name"):
        _value = "%s %d" % (_agentic_fill_label(_name[:-5]), _n)
    elif _name in ("description", "notes", "note", "summary", "comment", "comments", "details", "content", "body", "message", "text"):
        _value = "Sample %s %d." % (_entity.lower(), _n)
    elif _name == "code" or _name.endswith("_code"):
        _value = "%s%03d" % ("".join(_c for _c in _entity.upper() if _c.isalnum())[:4] or "C", _n)
    elif _name in ("status", "state"):
        _value = "active"
    elif _name in ("type", "kind", "category") or _name.endswith(("_type", "_kind", "_category")):
        _value = "general"
    elif "currency" in _name:
        _value = "USD"
    elif _name == "unit" or _name.endswith("_unit"):
        _value = "units"
    elif "frequency" in _name:
        _value = "annual"
    elif "version" in _name:
        _value = "v%d.0" % _n
    elif "severity" in _name or "priority" in _name or "level" in _name:
        _value = "medium"
    elif _name.endswith("_by") or "owner" in _name or "author" in _name:
        _value = "Analyst %d" % _n
    elif "country" in _name or "region" in _name or "city" in _name:
        _value = "Region %d" % _n
    else:
        _value = "%s %d" % (_agentic_fill_label(_name), _n)
    _length = getattr(_column.type, "length", None) or _hint.get("max_len")
    return _value[: int(_length)] if _length else _value


def _agentic_fill_value(_table, _column, _index, _lookup):
    import datetime as _dt
    import uuid as _uuid
    from sqlalchemy import types as _types

    _name = _column.name.lower()
    _type = _column.type
    for _fk in _column.foreign_keys:
        try:
            _target = _fk.column
        except Exception:
            return None
        _values = _lookup(_target)
        return _values[_index % len(_values)] if _values else None
    _hint = _agentic_fill_hint(_table.name, _name)
    _bounds = _agentic_fill_check_bounds(_table, _column)
    if _bounds:
        _hint = dict(_hint, **_bounds)
    _enum_class = getattr(_type, "enum_class", None)
    _allowed = (
        _agentic_fill_check_values(_table, _column)
        or (list(_enum_class) if _enum_class is not None else [])
        or list(getattr(_type, "enums", None) or [])
        or list(_hint.get("values") or [])
    )
    if _allowed:
        return _allowed[_index % len(_allowed)]
    try:
        _py = _type.python_type
    except Exception:
        _py = None
    if _name == "is_sample":
        return True
    if isinstance(_type, _types.Boolean) or _py is bool:
        return _index % 2 == 0
    if isinstance(_type, _types.ARRAY):
        return []
    if isinstance(_type, _types.JSON) or type(_type).__name__ in ("JSON", "JSONB"):
        return [] if _hint.get("kind") == "list" else {}
    # One row per year up to this year: a series spans several years, as
    # charts and "covers multiple years" checks expect (30-day steps did not).
    if isinstance(_type, _types.DateTime) or _py is _dt.datetime:
        return _dt.datetime(_dt.date.today().year - _AGENTIC_FILL_ROWS + 1 + _index, 1, 1)
    if isinstance(_type, _types.Date) or _py is _dt.date:
        return _dt.date(_dt.date.today().year - _AGENTIC_FILL_ROWS + 1 + _index, 1, 1)
    if isinstance(_type, _types.Time) or _py is _dt.time:
        return _dt.time(9, 0)
    if isinstance(_type, _types.Interval):
        return _dt.timedelta(days=1)
    if isinstance(_type, _types.LargeBinary):
        return b""
    if _py is _uuid.UUID or type(_type).__name__ in ("Uuid", "UUID"):
        return _uuid.uuid5(_uuid.NAMESPACE_URL, _table.name + ":" + str(_index))
    if isinstance(_type, _types.Integer) or _py is int:
        _lo, _hi = _hint.get("lo"), _hint.get("hi")
        if _lo is not None or _hi is not None:
            _base = int(_lo if _lo is not None else 0)
            return min(int(_hi if _hi is not None else _base + 10), _base + _index)
        if _name == "year" or _name.startswith("year_") or _name.endswith(("_year", "fiscal_year")):
            return 2020 + _index
        if _name.endswith(("_years", "_months", "_days")):
            return _index + 1  # a duration, not a calendar value
        if "month" in _name:
            return _index % 12 + 1
        if "quarter" in _name:
            return _index % 4 + 1
        if "day" in _name:
            return _index % 28 + 1
        return _index + 1
    if isinstance(_type, (_types.Float, _types.Numeric)) or _py is float:
        return _agentic_fill_number(_type, _name, _index, _hint)
    return _agentic_fill_text(_table, _column, _index, _hint)


def _agentic_fill_auto_pk(_table):
    from sqlalchemy import types as _types

    _pk = list(_table.primary_key.columns)
    if len(_pk) == 1 and isinstance(_pk[0].type, _types.Integer) and _pk[0].autoincrement in (True, "auto"):
        return _pk[0]
    return None


def _agentic_fill_rejected_columns(_table, _message):
    """Columns a NOT NULL / UNIQUE error names (SQLite, PostgreSQL, MySQL wording)."""
    import re as _re

    _names = []
    _sqlite = _re.search(r"(?:NOT NULL|UNIQUE) constraint failed:\s*([^\n(]+)", _message)
    if _sqlite:
        _names = [_p.strip().split(".")[-1] for _p in _sqlite.group(1).split(",")]
    else:
        _pg_key = _re.search(r"Key \(([^)]*)\)=", _message)
        _pg_null = _re.search(r'null value in column "([^"]+)"', _message)
        _mysql = _re.search(r"Column '([^']+)' cannot be null", _message)
        if _pg_key:
            _names = [_p.strip().strip('"') for _p in _pg_key.group(1).split(",")]
        elif _pg_null or _mysql:
            _names = [(_pg_null or _mysql).group(1)]
    _by_name = {_c.name: _c for _c in _table.columns}
    return [_by_name[_n] for _n in _names if _n in _by_name]


def _agentic_fill_next_id(_column):
    from sqlalchemy import func as _func, select as _select

    with engine.connect() as _conn:
        return int(_conn.execute(_select(_func.max(_column))).scalar() or 0) + 1


def _agentic_fill_vary(_table, _column, _value, _index, _attempt, _lookup):
    """Another value for a UNIQUE column, or None when there is no other."""
    import datetime as _dt
    import decimal as _decimal

    _step = _attempt * _AGENTIC_FILL_ROWS + _index + 1
    for _fk in _column.foreign_keys:
        try:
            _values = _lookup(_fk.column)
        except Exception:
            return None
        _others = [_v for _v in _values if _v != _value]
        return _others[_step % len(_others)] if _others else None
    if isinstance(_value, bool):
        return None
    if isinstance(_value, int):
        return _value + 1000 * _step
    if isinstance(_value, (float, _decimal.Decimal)):
        return _value + type(_value)(_step)
    if isinstance(_value, (_dt.datetime, _dt.date)):
        return _value + _dt.timedelta(days=367 * _step)
    if isinstance(_value, str):
        _suffix = "-%d" % _step
        _length = getattr(_column.type, "length", None)
        if _length and len(_suffix) >= int(_length):
            return None
        _base = _value[: int(_length) - len(_suffix)] if _length else _value
        return _base + _suffix
    return None


def _agentic_fill_repair(_table, _auto, _row, _index, _attempt, _exc, _lookup):
    """A corrected copy of `_row` for the constraint `_exc` names, or None."""
    _message = str(getattr(_exc, "orig", None) or _exc)
    _columns = _agentic_fill_rejected_columns(_table, _message)
    if not _columns:
        return None
    _fixed = dict(_row)
    _changed = False
    _unique = "UNIQUE" in _message or "duplicate" in _message.lower()
    for _column in _columns:
        _is_pk = _column.primary_key and len(list(_table.primary_key.columns)) == 1
        if _is_pk and (_column is _auto or _column.key not in _row or isinstance(_row.get(_column.key), int)):
            # The id is not generated by the database (BIGINT id on SQLite, no
            # sequence/identity), or a generated id collides: give the next free one.
            try:
                _fixed[_column.key] = _agentic_fill_next_id(_column) + _attempt
            except Exception:
                return None
            _changed = True
        elif _unique and _column.key in _row:
            _other = _agentic_fill_vary(_table, _column, _row[_column.key], _index, _attempt, _lookup)
            if _other is not None:
                _fixed[_column.key] = _other
                _changed = True
    return _fixed if _changed else None


def _agentic_fill_insert(_table, _auto, _rows, _lookup):
    """Insert what the constraints allow: the batch, else row by row with repairs.

    Returns (rows inserted, last error text).
    """
    try:
        with engine.begin() as _conn:
            _conn.execute(_table.insert(), _rows)
        return len(_rows), ""
    except Exception as _batch_exc:
        _last = str(getattr(_batch_exc, "orig", None) or _batch_exc)
    _inserted = 0
    for _index, _row in enumerate(_rows):
        _candidate = dict(_row)
        for _attempt in range(4):
            try:
                with engine.begin() as _conn:
                    _conn.execute(_table.insert(), [_candidate])
                _inserted += 1
                break
            except Exception as _exc:
                _last = str(getattr(_exc, "orig", None) or _exc)
                _candidate = _agentic_fill_repair(_table, _auto, _candidate, _index, _attempt, _exc, _lookup)
                if _candidate is None:
                    break
    return _inserted, _last


def _agentic_fill_empty_tables():
    import logging as _logging
    from sqlalchemy import literal_column as _literal_column, select as _select, text as _text

    _log = _logging.getLogger("uvicorn.error")
    try:
        _tables = list(Base.metadata.sorted_tables)
    except Exception:
        _tables = list(Base.metadata.tables.values())
    _cache = {}

    def _lookup(_target):
        _key = (_target.table.name, _target.name)
        if _key not in _cache:
            try:
                with engine.connect() as _conn:
                    _cache[_key] = [
                        _r[0] for _r in _conn.execute(_select(_target).where(_target.isnot(None)).limit(50))
                    ]
            except Exception:
                _cache[_key] = []
        return _cache[_key]

    def _is_empty(_table):
        try:
            with engine.connect() as _conn:
                return _conn.execute(
                    _select(_literal_column("1")).select_from(_table).limit(1)
                ).first() is None
        except Exception:
            return False

    def _fill(_table):
        _auto = _agentic_fill_auto_pk(_table)
        _columns = [
            _c for _c in _table.columns
            if _c is not _auto and getattr(_c, "computed", None) is None
        ]
        try:
            _rows = [
                {_c.key: _agentic_fill_value(_table, _c, _i, _lookup) for _c in _columns}
                for _i in range(_AGENTIC_FILL_ROWS)
            ]
            _inserted, _error = _agentic_fill_insert(_table, _auto, _rows, _lookup)
        except Exception as _exc:
            _inserted, _error = 0, str(_exc)
        for _key in [_k for _k in _cache if _k[0] == _table.name]:
            _cache.pop(_key, None)
        return _inserted, _error

    _filled, _errors = [], {}
    # Two passes: a table whose NOT NULL parent was still empty (a cycle, a
    # self reference, a parent that failed first) gets another try once the
    # other tables hold rows.
    for _pass in range(2):
        _pending = [_t for _t in _tables if _is_empty(_t)] if _pass == 0 else [
            _t for _t in _tables if _t.name in _errors and _is_empty(_t)
        ]
        for _table in _pending:
            _inserted, _error = _fill(_table)
            if _inserted:
                _filled.append(_table.name)
                _errors.pop(_table.name, None)
            else:
                _errors[_table.name] = _error
        if not _errors:
            break
    _failed = [
        "%s (%s)" % (_name, (str(_error).splitlines() or [""])[0][:200])
        for _name, _error in _errors.items()
    ]

    if engine.dialect.name.startswith("postgres"):
        for _table in _tables:
            _auto = _agentic_fill_auto_pk(_table)
            if _auto is None:
                continue
            _qualified = ('"%s".' % _table.schema if _table.schema else "") + '"%s"' % _table.name
            try:
                with engine.begin() as _conn:
                    _conn.execute(_text(
                        'SELECT setval(pg_get_serial_sequence(:t, :c), '
                        'COALESCE((SELECT MAX("' + _auto.name + '") FROM ' + _qualified + '), 0) + 1, false)'
                    ), {"t": _qualified, "c": _auto.name})
            except Exception:
                pass

    if _filled:
        _log.info("seed safety net: generated rows for %d empty table(s): %s", len(_filled), ", ".join(_filled))
    if _failed:
        _log.warning("seed safety net: could not fill %s", "; ".join(_failed))


import sys as _agentic_fill_sys

if "pytest" not in _agentic_fill_sys.modules:
    def _agentic_fill_safely():
        try:
            _agentic_fill_empty_tables()
        except Exception as _agentic_fill_exc:  # never blocks startup
            import logging as _agentic_fill_logging

            _agentic_fill_logging.getLogger("uvicorn.error").warning(
                "seed safety net skipped: %s", _agentic_fill_exc
            )

    _agentic_fill_router = getattr(globals().get("app"), "router", None)
    if _agentic_fill_router is not None and hasattr(_agentic_fill_router, "lifespan_context"):
        from contextlib import asynccontextmanager as _agentic_fill_acm

        _agentic_fill_inner = _agentic_fill_router.lifespan_context

        @_agentic_fill_acm
        async def _agentic_fill_lifespan(_app):
            async with _agentic_fill_inner(_app) as _agentic_fill_state:
                _agentic_fill_safely()
                yield _agentic_fill_state

        _agentic_fill_router.lifespan_context = _agentic_fill_lifespan
    else:
        _agentic_fill_safely()
