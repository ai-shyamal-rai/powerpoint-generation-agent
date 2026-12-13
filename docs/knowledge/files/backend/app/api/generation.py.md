---
type: Source File
title: backend/app/api/generation.py
description: This module exposes API routes for listing generation runs, starting generation, regenerating slides, and retrieving run details.
resource: backend/app/api/generation.py
tags:
- python
- api-routes
role: API routes
language: python
lines: 295
symbols: 4
source_sha256: 7593e76bafd42eac7952c695601a1dfa72b9127881491212e62cdbfd3546a375
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This module exposes API routes for listing generation runs, starting generation, regenerating slides, and retrieving run details.

# Functions and classes

### `list_generation_runs` — API endpoint · line 52

```
def list_generation_runs(project_id: uuid.UUID, db: Session=Depends(get_db))
```

This handler accepts a project UUID and database session, queries that project’s generation runs newest first, and returns a `RunList`.

### `start_generation_run` — API endpoint · line 90

```
def start_generation_run(project_id: uuid.UUID, request: GenerationStart, db: Session=Depends(get_db))
```

This handler accepts a project UUID, `GenerationStart` request, and database session, validates generation prerequisites, creates a run, and returns it as a `Run`, or responds with HTTP 409 when prerequisites fail.

### `regenerate_selected_slides` — API endpoint · line 126

```
def regenerate_selected_slides(project_id: uuid.UUID, run_id: uuid.UUID, request: RegenerateSlides, db: Session=Depends(get_db))
```

This handler accepts project and run UUIDs, a `RegenerateSlides` request, and database session, validates the run and stable slide IDs, regenerates those slides, and returns the updated `Run` or an HTTP error.

### `get_generation_run` — API endpoint · line 202

```
def get_generation_run(project_id: uuid.UUID, run_id: uuid.UUID, db: Session=Depends(get_db))
```

This handler accepts project and run UUIDs and a database session, retrieves the run and its associated details, and returns a `RunDetail` or an HTTP error if the run is unavailable.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/schemas/contracts.py](/files/backend/app/schemas/contracts.py.md)
- [backend/app/services/generation_workflow.py](/files/backend/app/services/generation_workflow.py.md)

Libraries: `uuid`, `typing`, `fastapi`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
