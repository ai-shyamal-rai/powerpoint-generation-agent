---
type: Source File
title: backend/tests/test_projects.py
description: 'Tests: `client`, `db`, `TestProjectCreation`, `TestProjectListing` and 3 more.'
resource: backend/tests/test_projects.py
tags:
- python
- tests
role: Tests
language: python
lines: 311
symbols: 23
source_sha256: 422a822729afc4292c6bd86ce314f6f1f63988ef304c9ca1cdce57d97bfba922
generated:
  by: agentic-sdlc/knowledge-1
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Tests: `client`, `db`, `TestProjectCreation`, `TestProjectListing` and 3 more.

# Functions and classes

### `client` — function · line 30

```
def client()
```

Create test client.

### `db` — function · line 38

```
def db()
```

Create database session for test.

### `TestProjectCreation` — class · line 47

```
class TestProjectCreation
```

Tests for project creation (AC-1).

#### `TestProjectCreation.test_create_project_with_name_only` — method · line 51

```
def test_create_project_with_name_only(self, client)
```

Creating a project with just a name should succeed.

#### `TestProjectCreation.test_create_project_with_full_settings` — method · line 66

```
def test_create_project_with_full_settings(self, client)
```

Creating a project with all settings should succeed.

#### `TestProjectCreation.test_create_project_missing_name_rejected` — method · line 95

```
def test_create_project_missing_name_rejected(self, client)
```

Omitting the name should be rejected with a field-specific error.

#### `TestProjectCreation.test_create_project_empty_name_rejected` — method · line 108

```
def test_create_project_empty_name_rejected(self, client)
```

Empty name should be rejected.

#### `TestProjectCreation.test_create_project_name_too_long_rejected` — method · line 116

```
def test_create_project_name_too_long_rejected(self, client)
```

Name exceeding max length should be rejected.

#### `TestProjectCreation.test_create_project_invalid_slide_range` — method · line 124

```
def test_create_project_invalid_slide_range(self, client)
```

Invalid slide min/max should be rejected.

### `TestProjectListing` — class · line 139

```
class TestProjectListing
```

Tests for project listing (AC-2).

#### `TestProjectListing.test_list_projects_empty` — method · line 143

```
def test_list_projects_empty(self, client)
```

Listing projects when none exist should return empty list.

#### `TestProjectListing.test_list_projects_with_data` — method · line 157

```
def test_list_projects_with_data(self, client)
```

Listing projects should return all projects.

#### `TestProjectListing.test_list_projects_filter_by_status` — method · line 173

```
def test_list_projects_filter_by_status(self, client)
```

Filtering by status should work.

### `TestProjectDetail` — class · line 190

```
class TestProjectDetail
```

Tests for project detail retrieval.

#### `TestProjectDetail.test_get_project_detail` — method · line 194

```
def test_get_project_detail(self, client)
```

Getting project detail should return project with files and outputs.

#### `TestProjectDetail.test_get_project_detail_not_found` — method · line 217

```
def test_get_project_detail_not_found(self, client)
```

Getting non-existent project should return 404.

#### `TestProjectDetail.test_get_project_empty_outputs` — method · line 225

```
def test_get_project_empty_outputs(self, client)
```

Project with no outputs should show empty output state.

### `TestProjectDeletion` — class · line 245

```
class TestProjectDeletion
```

Tests for project deletion.

#### `TestProjectDeletion.test_delete_project_schedules_deletion` — method · line 249

```
def test_delete_project_schedules_deletion(self, client)
```

Deleting a project should schedule it for deletion.

#### `TestProjectDeletion.test_delete_nonexistent_project` — method · line 268

```
def test_delete_nonexistent_project(self, client)
```

Deleting non-existent project should return 404.

### `TestProjectSettings` — class · line 275

```
class TestProjectSettings
```

Tests for project settings handling.

#### `TestProjectSettings.test_settings_default_values` — method · line 279

```
def test_settings_default_values(self, client)
```

Project without explicit settings should have defaults.

#### `TestProjectSettings.test_settings_validation_invalid_topics` — method · line 299

```
def test_settings_validation_invalid_topics(self, client)
```

Topics exceeding max length should be rejected.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/main.py](/files/backend/app/main.py.md)

Libraries: `uuid`, `datetime`, `pytest`, `fastapi.testclient`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
