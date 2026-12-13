---
type: Source File
title: backend/app/main.py
description: This module initializes the FastAPI application, prepares database tables, registers API routes, and serves the application health checks and frontend files.
resource: backend/app/main.py
tags:
- python
- application-entry-point
role: Application entry point
language: python
lines: 933
symbols: 33
source_sha256: 1785b58338a26e8b0a0f1d30e9bab8d7c1aa0c2b9241e0ea8d1dd3a62a913056
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This module initializes the FastAPI application, prepares database tables, registers API routes, and serves the application health checks and frontend files.

# Functions and classes

### `_agentic_unify_metadata` — function · line 31

```
def _agentic_unify_metadata()
```

This function scans loaded `app` modules and copies tables from their SQLAlchemy metadata into `Base.metadata` when their table keys are not already present.

### `_agentic_type_family` — function · line 58

```
def _agentic_type_family(_type)
```

This function accepts a SQLAlchemy column type and returns a broad type-family label such as `uuid`, `integer`, or `text`.

### `_agentic_key_type_mismatches` — function · line 73

```
def _agentic_key_type_mismatches(_tables)
```

This function accepts SQLAlchemy tables and returns descriptions of foreign-key columns whose type families differ from their referenced columns.

### `_agentic_drop_drifted_tables` — function · line 89

```
def _agentic_drop_drifted_tables(_log, _tables)
```

This function accepts a logger and SQLAlchemy tables, and in a PostgreSQL QA run drops existing tables whose primary-key or foreign-key types differ from the models.

### `_agentic_create_each` — function · line 124

```
def _agentic_create_each(_log, _tables)
```

This function accepts a logger and tables, tries to create them together and then individually if needed, logging failures while continuing with other tables.

### `_agentic_create_tables_safely` — function · line 158

```
def _agentic_create_tables_safely()
```

This function safely prepares and creates the application’s SQLAlchemy tables, handling metadata and per-table creation failures without aborting startup.

### `_ensure_additive_schema_updates` — function · line 198

```
def _ensure_additive_schema_updates()
```

This function applies additive database schema updates so existing databases can gain supported schema changes without dropping deployed tables.

### `_agentic_additive_schema_updates_unsafe` — function · line 208

```
def _agentic_additive_schema_updates_unsafe()
```

This function performs the additive schema updates that are isolated behind the safer schema-update wrapper.

### `lifespan` — function · line 255

```
async def lifespan(app: FastAPI)
```

This FastAPI lifespan context manager performs application startup and shutdown work, including database schema preparation.

### `health_check` — API endpoint · line 291

```
async def health_check()
```

This handler returns the application’s basic health-check response.

### `api_health_check` — API endpoint · line 297

```
async def api_health_check()
```

This handler returns the API health-check response.

### `_spa_media_type` — function · line 327

```
def _spa_media_type(path)
```

This function accepts a static-file path and returns the media type used to serve it as part of the frontend.

### `_spa_file_response` — function · line 331

```
def _spa_file_response(path)
```

This function accepts a static-file path and returns a response for serving that file.

### `_spa_find_static_dir` — function · line 336

```
def _spa_find_static_dir() -> _SpaPath
```

This function searches for the frontend static-file directory and returns its path when found.

### `_agentic_spa_root` — API endpoint · line 358

```
async def _agentic_spa_root()
```

This handler serves the frontend application’s root page.

### `_agentic_spa_fallback` — API endpoint · line 366

```
async def _agentic_spa_fallback(full_path: str)
```

This handler serves the frontend application for paths not handled by API routes, subject to the static-file fallback logic.

### `_agentic_bootstrap_tables` — function · line 397

```
def _agentic_bootstrap_tables() -> None
```

This function initializes the database tables and any startup data needed by the application.

### `_agentic_fill_label` — function · line 461

```
def _agentic_fill_label(_text)
```

This function accepts an entity or field description and returns a human-readable label for generated fill data.

### `_agentic_fill_entity` — function · line 465

```
def _agentic_fill_entity(_table_name)
```

This function accepts an entity description and returns a suitable entity value for generated fill data.

### `_agentic_fill_hint` — function · line 477

```
def _agentic_fill_hint(_table_name, _column_name)
```

This function accepts a field or column description and returns a hint used to choose a fill value.

### `_agentic_fill_check_sql` — function · line 488

```
def _agentic_fill_check_sql(_table, _column)
```

This function accepts a SQL check constraint and returns information used to generate a value satisfying that constraint.

### `_agentic_fill_check_values` — function · line 505

```
def _agentic_fill_check_values(_table, _column)
```

This function accepts check-constraint information and returns candidate values usable for satisfying it.

### `_agentic_fill_check_bounds` — function · line 519

```
def _agentic_fill_check_bounds(_table, _column)
```

This function accepts check-constraint information and returns any numeric bounds it identifies.

### `_agentic_fill_number` — function · line 544

```
def _agentic_fill_number(_type, _name, _index, _hint)
```

This function accepts numeric field information and returns a number suitable for filling that field.

### `_agentic_fill_text` — function · line 570

```
def _agentic_fill_text(_table, _column, _index, _hint)
```

This function accepts field information and returns text suitable for filling that field.

### `_agentic_fill_value` — function · line 616

```
def _agentic_fill_value(_table, _column, _index, _lookup)
```

This function accepts a column and related fill context and returns a value suitable for inserting into the column.

### `_agentic_fill_auto_pk` — function · line 690

```
def _agentic_fill_auto_pk(_table)
```

This function accepts a table column and fill context and returns a value for an automatically generated primary key when one is needed.

### `_agentic_fill_rejected_columns` — function · line 699

```
def _agentic_fill_rejected_columns(_table, _message)
```

This function accepts rejected fill-column information and returns the column names to exclude from subsequent insert attempts.

### `_agentic_fill_next_id` — function · line 719

```
def _agentic_fill_next_id(_column)
```

This function accepts table or column information and returns the next identifier value for fill data.

### `_agentic_fill_vary` — function · line 726

```
def _agentic_fill_vary(_table, _column, _value, _index, _attempt, _lookup)
```

This function accepts a fill value and variation context and returns a varied value for another generated row.

### `_agentic_fill_repair` — function · line 757

```
def _agentic_fill_repair(_table, _auto, _row, _index, _attempt, _exc, _lookup)
```

This function accepts fill data and insertion-failure information and returns repaired data for a retry.

### `_agentic_fill_insert` — function · line 784

```
def _agentic_fill_insert(_table, _auto, _rows, _lookup)
```

This function accepts a database table and fill data and attempts to insert the data, returning the insertion result.

### `_agentic_fill_empty_tables` — function · line 812

```
def _agentic_fill_empty_tables()
```

This function fills eligible empty database tables with generated values so the application has data available.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/api/__init__.py](/files/backend/app/api/__init__.py.md)

Libraries: `os`, `sys`, `sqlalchemy`, `logging`, `contextlib`, `fastapi`, `fastapi.middleware.cors`, `mimetypes`, `pathlib`, `fastapi.responses`

# Related

- [Architecture overview](/architecture.md)
