---
type: Source File
title: backend/app/api/outlines.py
description: This module exposes API routes for retrieving and editing project slide outlines, approving them, and overriding slide layout mappings.
resource: backend/app/api/outlines.py
tags:
- python
- api-routes
role: API routes
language: python
lines: 377
symbols: 4
source_sha256: c4d2595bed39db95fb1f8390b39538c322d4ab31a955605db6425d0543d3ea1b
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This module exposes API routes for retrieving and editing project slide outlines, approving them, and overriding slide layout mappings.

# Functions and classes

### `get_outline` — API endpoint · line 49

```
def get_outline(project_id: uuid.UUID, db: Session=Depends(get_db))
```

This handler accepts a project UUID and database session, finds the latest slide plan and its ordered items and layout mappings, and returns an `Outline` or HTTP 404 when no plan exists.

### `update_outline` — API endpoint · line 120

```
def update_outline(project_id: uuid.UUID, update: OutlineUpdate, db: Session=Depends(get_db))
```

This handler accepts a project UUID, `OutlineUpdate` request, and database session, creates the next draft plan with its slide items after validating sequential positions, and returns the new `Outline`.

### `approve_outline` — API endpoint · line 212

```
def approve_outline(project_id: uuid.UUID, db: Session=Depends(get_db))
```

This handler accepts a project UUID and database session, approves the project’s current outline according to the route’s validation rules, and returns the resulting outline response or an HTTP error.

### `override_slide_layout` — API endpoint · line 285

```
def override_slide_layout(project_id: uuid.UUID, stable_slide_id: uuid.UUID, override: LayoutOverride, db: Session=Depends(get_db))
```

This handler accepts project, slide, and layout identifiers with a layout-override request and database session, updates the slide’s layout mapping, and returns the resulting mapping or an HTTP error.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/schemas/contracts.py](/files/backend/app/schemas/contracts.py.md)

Libraries: `uuid`, `datetime`, `typing`, `fastapi`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
