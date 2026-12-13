---
type: Source File
title: backend/app/api/conflicts.py
description: This module exposes API routes for listing project conflicts with source evidence and recording their resolutions.
resource: backend/app/api/conflicts.py
tags:
- python
- api-routes
role: API routes
language: python
lines: 159
symbols: 2
source_sha256: 8a66a5cdf701baa578f039b38b3f59f4747724bdc5cace42f610ff8e86dea095
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This module exposes API routes for listing project conflicts with source evidence and recording their resolutions.

# Functions and classes

### `list_conflicts` — API endpoint · line 31

```
def list_conflicts(project_id: uuid.UUID, status: Optional[str]=Query(None, pattern='^(unresolved|resolved)$'), db: Session=Depends(get_db))
```

This handler accepts a project UUID, optional `unresolved` or `resolved` status filter, and database session, and returns a `ConflictList` containing conflicts and their evidence citations.

### `resolve_conflict` — API endpoint · line 79

```
def resolve_conflict(project_id: uuid.UUID, conflict_id: uuid.UUID, resolution: ConflictResolution, db: Session=Depends(get_db))
```

This handler accepts project and conflict UUIDs, a `ConflictResolution` request, and database session, validates and records the selected source, corrected value, or claim removal, then returns the resolved conflict with its evidence.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/schemas/contracts.py](/files/backend/app/schemas/contracts.py.md)

Libraries: `uuid`, `typing`, `fastapi`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
