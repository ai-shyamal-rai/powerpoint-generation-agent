---
type: Source File
title: backend/app/api/outputs.py
description: Provides an API route for downloading ready output artifacts associated with a project.
resource: backend/app/api/outputs.py
tags:
- python
- api-routes
role: API routes
language: python
lines: 114
symbols: 1
source_sha256: be39690189f0bb597232bd7af6c6672b9d432a4c65f3c526079946a9bf4472db
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Provides an API route for downloading ready output artifacts associated with a project.

# Functions and classes

### `download_artifact` — API endpoint · line 47

```
def download_artifact(project_id: uuid.UUID, artifact_id: uuid.UUID, db: Session=Depends(get_db))
```

Accepts a project UUID and artifact UUID, checks that the artifact is ready and has not failed integrity checks, retrieves its content, and returns a PPTX or generic file response or the decoded JSON traceability report.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/schemas/contracts.py](/files/backend/app/schemas/contracts.py.md)
- [backend/app/services/artifact_storage.py](/files/backend/app/services/artifact_storage.py.md)
- [backend/app/services/presentation_rendering.py](/files/backend/app/services/presentation_rendering.py.md)

Libraries: `uuid`, `typing`, `fastapi`, `fastapi.responses`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
