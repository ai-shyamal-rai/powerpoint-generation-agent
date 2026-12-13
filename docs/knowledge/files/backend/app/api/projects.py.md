---
type: Source File
title: backend/app/api/projects.py
description: This module exposes API routes for creating, listing, retrieving, and deleting projects and their associated project data.
resource: backend/app/api/projects.py
tags:
- python
- api-routes
role: API routes
language: python
lines: 284
symbols: 4
source_sha256: a18f95b405e99cb69faff891e20887408107abc82b3adb13c5766e6dfb649d17
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This module exposes API routes for creating, listing, retrieving, and deleting projects and their associated project data.

# Functions and classes

### `list_projects` — API endpoint · line 41

```
def list_projects(status: Optional[str]=Query(None, max_length=40), db: Session=Depends(get_db))
```

This handler accepts an optional status filter and database session, queries projects ordered by most recent update, and returns a `ProjectList` with each project’s settings.

### `create_project` — API endpoint · line 96

```
def create_project(project_create: ProjectCreate, db: Session=Depends(get_db))
```

This handler accepts a `ProjectCreate` request and database session, creates a project and its supplied or default settings, and returns the created `Project`.

### `get_project` — API endpoint · line 168

```
def get_project(project_id: uuid.UUID, db: Session=Depends(get_db))
```

This handler accepts a project UUID and database session, retrieves the project and its associated detail data, and returns a `ProjectDetail` or HTTP 404 if the project is not found.

### `delete_project` — API endpoint · line 262

```
def delete_project(project_id: uuid.UUID, db: Session=Depends(get_db))
```

This handler accepts a project UUID and database session, deletes the project and returns its deletion status or an HTTP error if the project cannot be found or deleted.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/schemas/contracts.py](/files/backend/app/schemas/contracts.py.md)

Libraries: `uuid`, `datetime`, `typing`, `fastapi`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
