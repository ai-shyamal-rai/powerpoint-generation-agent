---
type: Source File
title: backend/app/database.py
description: Configures the SQLAlchemy database engine and session infrastructure used by the application.
resource: backend/app/database.py
tags:
- python
- database-connection
role: Database connection
language: python
lines: 104
symbols: 2
source_sha256: 43f4de2c8d89962deaef084b48a0fd487b0ca9172edd8f98c870afc1494f1a65
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Configures the SQLAlchemy database engine and session infrastructure used by the application.

# Functions and classes

### `_agentic_coerce_fk_ids` — function · line 39

```
def _agentic_coerce_fk_ids(session, _flush_context, _instances)
```

Receives a SQLAlchemy session before it flushes and replaces scalar foreign-key attributes holding ORM objects with the referenced objects' IDs when available.

### `get_db` — function · line 69

```
def get_db()
```

Creates a database session, yields it to a caller, and closes it when the caller is finished.

# Dependencies

Project files this file uses:

- [backend/secretsmanager.py](/files/backend/secretsmanager.py.md)
- [backend/app/agentic_db_schema.py](/files/backend/app/agentic_db_schema.py.md)

Libraries: `logging`, `os`, `sys`, `sqlalchemy`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
