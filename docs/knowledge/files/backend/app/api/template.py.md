---
type: Source File
title: backend/app/api/template.py
description: This module exposes API routes for analyzing a project’s uploaded presentation template, retrieving its profile, and correcting detected pattern labels.
resource: backend/app/api/template.py
tags:
- python
- api-routes
role: API routes
language: python
lines: 234
symbols: 3
source_sha256: 3287e714eadbbc09cdcc3e3b2c034fdb0904668e73f279988dc6c21a0f86f801
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This module exposes API routes for analyzing a project’s uploaded presentation template, retrieving its profile, and correcting detected pattern labels.

# Functions and classes

### `analyse_template` — API endpoint · line 59

```
def analyse_template(project_id: uuid.UUID, db: Session=Depends(get_db))
```

This handler accepts a project UUID and database session, checks for a project and uploaded template file, runs template analysis on the stored file content, and returns a `WorkflowStatus` or an HTTP error.

### `get_template_profile_endpoint` — API endpoint · line 135

```
def get_template_profile_endpoint(project_id: uuid.UUID, db: Session=Depends(get_db))
```

This handler accepts a project UUID and database session, retrieves the template profile with its layouts and slide patterns, and returns a `TemplateProfile` response or HTTP 404 if unavailable.

### `correct_pattern_label` — API endpoint · line 196

```
def correct_pattern_label(project_id: uuid.UUID, pattern_id: uuid.UUID, correction: PatternCorrection, db: Session=Depends(get_db))
```

This handler accepts project and pattern UUIDs, a `PatternCorrection` request, and database session, updates the detected pattern’s label, and returns the corrected `Pattern` or an HTTP error.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/schemas/contracts.py](/files/backend/app/schemas/contracts.py.md)
- [backend/app/services/template_analysis.py](/files/backend/app/services/template_analysis.py.md)
- [backend/app/services/artifact_storage.py](/files/backend/app/services/artifact_storage.py.md)

Libraries: `uuid`, `typing`, `fastapi`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
