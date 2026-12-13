---
type: Source File
title: backend/app/services/file_validation.py
description: This service validates uploaded template and source files and creates or updates their file-asset records.
resource: backend/app/services/file_validation.py
tags:
- python
- business-logic-service
role: Business logic (service)
language: python
lines: 320
symbols: 9
source_sha256: 76a2e3c8acc50220c17e811e8aaa09a55bdd0197af8dd20cc0429d60200656a0
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This service validates uploaded template and source files and creates or updates their file-asset records.

# Functions and classes

### `compute_sha256` — function · line 34

```
def compute_sha256(content: bytes) -> str
```

Given file bytes, returns their SHA-256 hash as a hexadecimal string.

### `validate_file_format` — function · line 39

```
def validate_file_format(filename: str, role: str) -> Tuple[bool, Optional[str]]
```

Given a filename and role, returns whether its extension is allowed and either the detected format or an error message.

### `validate_file_size` — function · line 73

```
def validate_file_size(size_bytes: int) -> Tuple[bool, Optional[str]]
```

Given a byte count, returns whether it is within the allowed size range and an optional error message.

### `check_duplicate_upload` — function · line 94

```
def check_duplicate_upload(db: Session, project_id: uuid.UUID, sha256: str) -> Tuple[bool, Optional[FileAsset]]
```

Given a database session, project UUID, and SHA-256 hash, returns whether the project already has that file and the matching asset if found.

### `validate_file_not_encrypted` — function · line 114

```
def validate_file_not_encrypted(content: bytes, file_format: str) -> Tuple[bool, Optional[str]]
```

Given file bytes and format, returns whether the file appears unencrypted and an optional error message.

### `validate_file_not_corrupt` — function · line 141

```
def validate_file_not_corrupt(content: bytes, file_format: str) -> Tuple[bool, Optional[str]]
```

Given file bytes and format, performs basic Office ZIP-structure checks and returns whether they pass and an optional error message.

### `validate_upload` — function · line 172

```
def validate_upload(db: Session, project_id: uuid.UUID, filename: str, content: bytes, role: str) -> Tuple[bool, List[str], Optional[str], Optional[str]]
```

Given a database session, project UUID, filename, file bytes, and role, returns overall validity, warnings, detected format, and an error message if validation fails.

### `create_file_asset` — function · line 242

```
def create_file_asset(db: Session, project_id: uuid.UUID, filename: str, file_format: str, role: str, size_bytes: int, sha256: str, storage_key: str, warnings: List[str]) -> FileAsset
```

Given a database session and uploaded-file metadata, creates and returns a file-asset record.

### `update_processing_status` — function · line 290

```
def update_processing_status(db: Session, file_asset_id: uuid.UUID, status: str, warnings: Optional[List[str]]=None) -> Optional[FileAsset]
```

Given a database session, file-asset identifier, and processing status information, updates and returns the file asset.

# Dependencies

Project files this file uses:

- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)

Libraries: `hashlib`, `logging`, `uuid`, `typing`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
