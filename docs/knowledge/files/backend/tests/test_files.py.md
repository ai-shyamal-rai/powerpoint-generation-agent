---
type: Source File
title: backend/tests/test_files.py
description: 'Tests: `client`, `db`, `create_test_project`, `create_minimal_pptx` and 5 more.'
resource: backend/tests/test_files.py
tags:
- python
- tests
role: Tests
language: python
lines: 377
symbols: 23
source_sha256: 477ebe3612ffdcfe4478ed59941c8f362888b25a42dfa8f037033468b9544d49
generated:
  by: agentic-sdlc/knowledge-1
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Tests: `client`, `db`, `create_test_project`, `create_minimal_pptx` and 5 more.

# Functions and classes

### `client` — function · line 31

```
def client()
```

Handles client.

### `db` — function · line 36

```
def db()
```

Handles db.

### `create_test_project` — function · line 44

```
def create_test_project(db: Session, name: str='File Test Project') -> Project
```

Helper to create a test project.

### `create_minimal_pptx` — function · line 61

```
def create_minimal_pptx() -> bytes
```

Create a minimal valid PPTX file.

### `create_minimal_docx` — function · line 72

```
def create_minimal_docx() -> bytes
```

Create a minimal valid DOCX file.

### `TestFileUploadValidation` — class · line 83

```
class TestFileUploadValidation
```

Tests for file upload validation (AC-3).

#### `TestFileUploadValidation.test_upload_valid_pptx_template` — method · line 87

```
def test_upload_valid_pptx_template(self, client: TestClient, db: Session)
```

Test uploading a valid PPTX template file.

#### `TestFileUploadValidation.test_upload_valid_pptx_source` — method · line 108

```
def test_upload_valid_pptx_source(self, client: TestClient, db: Session)
```

Test uploading a valid PPTX source file.

#### `TestFileUploadValidation.test_upload_valid_docx_source` — method · line 127

```
def test_upload_valid_docx_source(self, client: TestClient, db: Session)
```

Test uploading a valid DOCX source file.

#### `TestFileUploadValidation.test_upload_unsupported_format_rejected` — method · line 146

```
def test_upload_unsupported_format_rejected(self, client: TestClient, db: Session)
```

Test that unsupported file formats are rejected.

#### `TestFileUploadValidation.test_upload_template_as_docx_rejected` — method · line 163

```
def test_upload_template_as_docx_rejected(self, client: TestClient, db: Session)
```

Test that DOCX templates are rejected (only PPTX allowed).

#### `TestFileUploadValidation.test_upload_empty_file_rejected` — method · line 179

```
def test_upload_empty_file_rejected(self, client: TestClient, db: Session)
```

Test that empty files are rejected.

#### `TestFileUploadValidation.test_upload_corrupt_file_rejected` — method · line 193

```
def test_upload_corrupt_file_rejected(self, client: TestClient, db: Session)
```

Test that corrupt files are rejected.

#### `TestFileUploadValidation.test_upload_duplicate_file_rejected` — method · line 208

```
def test_upload_duplicate_file_rejected(self, client: TestClient, db: Session)
```

Test that duplicate file uploads are rejected.

#### `TestFileUploadValidation.test_upload_invalid_role_rejected` — method · line 235

```
def test_upload_invalid_role_rejected(self, client: TestClient, db: Session)
```

Test that invalid role values are rejected.

#### `TestFileUploadValidation.test_upload_to_nonexistent_project` — method · line 251

```
def test_upload_to_nonexistent_project(self, client: TestClient)
```

Test uploading to a non-existent project.

### `TestFileAssetRetrieval` — class · line 265

```
class TestFileAssetRetrieval
```

Tests for file asset retrieval.

#### `TestFileAssetRetrieval.test_get_project_files` — method · line 269

```
def test_get_project_files(self, client: TestClient, db: Session)
```

Test retrieving files for a project.

#### `TestFileAssetRetrieval.test_get_project_files_empty` — method · line 306

```
def test_get_project_files_empty(self, client: TestClient, db: Session)
```

Test retrieving files for a project with no files.

### `TestFileSizeLimits` — class · line 318

```
class TestFileSizeLimits
```

Tests for file size validation.

#### `TestFileSizeLimits.test_upload_oversized_file_rejected` — method · line 322

```
def test_upload_oversized_file_rejected(self, client: TestClient, db: Session)
```

Test that files exceeding size limit are rejected.

### `TestTemplateReplacement` — class · line 342

```
class TestTemplateReplacement
```

Tests for template replacement behavior.

#### `TestTemplateReplacement.test_replace_existing_template` — method · line 346

```
def test_replace_existing_template(self, client: TestClient, db: Session)
```

Test that uploading a new template shows replacement warning.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/main.py](/files/backend/app/main.py.md)

Libraries: `io`, `uuid`, `zipfile`, `pytest`, `fastapi.testclient`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
