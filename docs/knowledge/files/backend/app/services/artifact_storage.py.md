---
type: Source File
title: backend/app/services/artifact_storage.py
description: This service stores and retrieves generated artifacts and uploaded files on the configured local filesystem while maintaining database records and retention status.
resource: backend/app/services/artifact_storage.py
tags:
- python
- business-logic-service
role: Business logic (service)
language: python
lines: 262
symbols: 8
source_sha256: 2ee7f0e6208f6dc1913001fef78ff662b766e091613b6d9d1125a5d196c95166
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This service stores and retrieves generated artifacts and uploaded files on the configured local filesystem while maintaining database records and retention status.

# Functions and classes

### `_ensure_storage_path` — function · line 34

```
def _ensure_storage_path()
```

Creates the configured artifact storage directory if it does not already exist.

### `store_artifact` — function · line 39

```
def store_artifact(db: Session, project_id: uuid.UUID, run_id: uuid.UUID, artifact_type: str, filename: str, content: bytes, retention_days: int=30) -> OutputArtifact
```

Given a database session, project UUID, run UUID, artifact type, filename, bytes, and retention period, writes the artifact and returns its database record.

### `retrieve_artifact` — function · line 100

```
def retrieve_artifact(db: Session, artifact_id: uuid.UUID) -> Optional[bytes]
```

Given a database session and artifact UUID, returns the stored artifact bytes, or None if its record or file is missing.

### `delete_artifact` — function · line 124

```
def delete_artifact(db: Session, artifact_id: uuid.UUID) -> bool
```

Given a database session and artifact UUID, deletes the artifact file and database record and returns whether it was found and deleted.

### `cleanup_expired_artifacts` — function · line 157

```
def cleanup_expired_artifacts(db: Session) -> int
```

Given a database session, deletes artifacts whose expiry time has passed and returns the number deleted.

### `update_artifact_status` — function · line 184

```
def update_artifact_status(db: Session, artifact_id: uuid.UUID, integrity_status: Optional[str]=None, readiness_status: Optional[str]=None) -> Optional[OutputArtifact]
```

Given a database session, artifact UUID, and optional integrity and readiness statuses, updates and returns the artifact or None if it is missing.

### `store_file_upload` — function · line 215

```
def store_file_upload(project_id: uuid.UUID, file_id: uuid.UUID, content: bytes, filename: str) -> str
```

Given upload details and file bytes, stores the uploaded file and returns its storage result.

### `retrieve_file_upload` — function · line 246

```
def retrieve_file_upload(storage_key: str) -> Optional[bytes]
```

Given file-upload identifying information, returns the stored upload bytes if available.

# Dependencies

Project files this file uses:

- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)

Libraries: `logging`, `os`, `shutil`, `uuid`, `datetime`, `typing`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
