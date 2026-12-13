---
type: Source File
title: backend/app/api/content.py
description: Provides an API route for searching and filtering extracted content units within a project.
resource: backend/app/api/content.py
tags:
- python
- api-routes
role: API routes
language: python
lines: 102
symbols: 1
source_sha256: 14db1f87d49ed05ea2b97f32855c6c7f4d09706eedd61571bef556f9043046f8
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Provides an API route for searching and filtering extracted content units within a project.

# Functions and classes

### `search_content_units` — API endpoint · line 31

```
def search_content_units(project_id: uuid.UUID, q: Optional[str]=Query(None, max_length=500), file_asset_id: Optional[uuid.UUID]=None, location: Optional[str]=Query(None, max_length=255), topic_id: Optional[uuid.UUID]=None, offset: int=Query(0, ge=0), limit: int=Query(25, ge=1, le=100), db: Session=Depends(get_db))
```

Accepts a project UUID and optional text, file, location, and topic filters plus pagination parameters, then returns matching content units ordered by importance with their topic IDs and the total count.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/schemas/contracts.py](/files/backend/app/schemas/contracts.py.md)

Libraries: `uuid`, `typing`, `fastapi`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
