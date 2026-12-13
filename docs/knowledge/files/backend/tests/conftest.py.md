---
type: Source File
title: backend/tests/conftest.py
description: Backend test setup, written by the pipeline (AGENTIC_SDLC_TEST_HARNESS).
resource: backend/tests/conftest.py
tags:
- python
- tests
role: Tests
language: python
lines: 277
symbols: 17
source_sha256: 0d44e3761e4159d499eb73b139b480e87d380c5c11d71acc817378076d496790
generated:
  by: agentic-sdlc/knowledge-1
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Backend test setup, written by the pipeline (AGENTIC_SDLC_TEST_HARNESS).

# Functions and classes

### `_require_app` — function · line 63

```
def _require_app()
```

Handles require app.

### `_postgres_length_checks` — function · line 69

```
def _postgres_length_checks()
```

SQLite ignores VARCHAR(n); PostgreSQL refuses a longer value.

### `_fresh_tables` — function · line 91

```
def _fresh_tables()
```

Handles fresh tables.

### `_TestTimeout` — class · line 117

```
class _TestTimeout(Exception)
```

Class for test timeout.

### `_time_limited` — function · line 121

```
def _time_limited(phase)
```

Stop one stuck test (setup / call / teardown) instead of the whole run.

### `_sqlite_file` — function · line 162

```
def _sqlite_file()
```

The SQLite file the app uses, or None (other databases are never reset).

### `_copy_sqlite` — function · line 172

```
def _copy_sqlite(source, target)
```

Handles copy sqlite. Takes `source`, `target`.

### `_agentic_startup_state` — function · line 187

```
def _agentic_startup_state(tmp_path_factory)
```

The database as production has it after startup, saved once.

### `_agentic_fresh_tables` — function · line 222

```
def _agentic_fresh_tables()
```

Every test starts from the startup state; what a test writes is gone after it.

### `_client` — function · line 233

```
def _client()
```

Handles client.

### `client` — function · line 241

```
def client()
```

Handles client.

### `test_client` — function · line 246

```
def test_client()
```

Handles test client.

### `_session` — function · line 250

```
def _session()
```

Handles session.

### `db` — function · line 261

```
def db()
```

Handles db.

### `db_session` — function · line 266

```
def db_session()
```

Handles db session.

### `session` — function · line 271

```
def session()
```

Handles session.

### `override_get_db` — function · line 275

```
def override_get_db()
```

Handles override get db.

# Dependencies

Libraries: `importlib`, `os`, `signal`, `sys`, `threading`, `pathlib`, `pytest`

# Related

- [Architecture overview](/architecture.md)
