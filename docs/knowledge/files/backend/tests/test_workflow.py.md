---
type: Source File
title: backend/tests/test_workflow.py
description: Provides API workflow tests and database helpers for outlines, conflicts, generation runs, template analysis, and slide-layout overrides.
resource: backend/tests/test_workflow.py
tags:
- python
- tests
role: Tests
language: python
lines: 737
symbols: 35
source_sha256: d6d8ba3540110d31e80c9845a1e588af84b3035411adec99f49a263652035b92
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Provides API workflow tests and database helpers for outlines, conflicts, generation runs, template analysis, and slide-layout overrides.

# Functions and classes

### `client` — function · line 41

```
def client()
```

Creates and provides a module-scoped FastAPI TestClient, creating database tables before the tests and dropping them afterward.

### `db` — function · line 49

```
def db()
```

Provides a SQLAlchemy SessionLocal session to a test and closes it afterward.

### `create_test_project` — function · line 58

```
def create_test_project(db: Session, name: str=None) -> Project
```

Accepts a database session and optional name, creates a project with settings and setup status, and returns the Project model.

### `create_test_file_asset` — function · line 71

```
def create_test_file_asset(db: Session, project_id: uuid.UUID, role: str='source') -> FileAsset
```

Accepts a session, project ID, and optional role, creates a sample PPTX FileAsset, and returns it.

### `create_approved_outline` — function · line 89

```
def create_approved_outline(db: Session, project_id: uuid.UUID) -> SlidePlan
```

Accepts a session and project ID, creates an approved version-one SlidePlan with one slide item, and returns the plan.

### `TestOutlineWorkflow` — class · line 115

```
class TestOutlineWorkflow
```

Groups tests for creating, updating, and approving project outlines.

#### `TestOutlineWorkflow.test_create_outline` — method · line 119

```
def test_create_outline(self, client, db)
```

Uses the client and database session to test creating a draft outline through PUT /api/projects/{project_id}/outline.

#### `TestOutlineWorkflow.test_create_outline_sequential_positions_required` — method · line 147

```
def test_create_outline_sequential_positions_required(self, client, db)
```

Uses the client and database session to test that outline slide positions must be sequential starting at one.

#### `TestOutlineWorkflow.test_approve_outline` — method · line 168

```
def test_approve_outline(self, client, db)
```

Uses the client and database session to test approving a draft outline.

#### `TestOutlineWorkflow.test_approve_nonexistent_outline` — method · line 196

```
def test_approve_nonexistent_outline(self, client, db)
```

Uses the client and database session to test approval behavior when the project has no outline.

#### `TestOutlineWorkflow.test_approve_empty_outline` — method · line 204

```
def test_approve_empty_outline(self, client, db)
```

Uses the client and database session to test approval behavior for an empty outline.

#### `TestOutlineWorkflow.test_update_outline_creates_new_version` — method · line 224

```
def test_update_outline_creates_new_version(self, client, db)
```

Uses the client and database session to test that updating an outline creates a new version.

### `TestConflictResolution` — class · line 265

```
class TestConflictResolution
```

Groups tests for listing, filtering, and resolving project conflicts.

#### `TestConflictResolution.test_list_conflicts_empty` — method · line 269

```
def test_list_conflicts_empty(self, client, db)
```

Uses the client and database session to test listing conflicts when none exist.

#### `TestConflictResolution.test_list_conflicts_with_data` — method · line 280

```
def test_list_conflicts_with_data(self, client, db)
```

Uses the client and database session to test listing conflicts when conflict data exists.

#### `TestConflictResolution.test_filter_conflicts_by_status` — method · line 302

```
def test_filter_conflicts_by_status(self, client, db)
```

Uses the client and database session to test filtering conflicts by status.

#### `TestConflictResolution.test_resolve_conflict_select_source` — method · line 335

```
def test_resolve_conflict_select_source(self, client, db)
```

Uses the client and database session to test resolving a conflict by selecting a source.

#### `TestConflictResolution.test_resolve_conflict_corrected_value` — method · line 378

```
def test_resolve_conflict_corrected_value(self, client, db)
```

Uses the client and database session to test resolving a conflict with a corrected value.

#### `TestConflictResolution.test_resolve_conflict_remove_claim` — method · line 407

```
def test_resolve_conflict_remove_claim(self, client, db)
```

Uses the client and database session to test resolving a conflict by removing a claim.

#### `TestConflictResolution.test_resolve_nonexistent_conflict` — method · line 433

```
def test_resolve_nonexistent_conflict(self, client, db)
```

Uses the client and database session to test resolution behavior for a conflict that does not exist.

### `TestGenerationWorkflow` — class · line 445

```
class TestGenerationWorkflow
```

Groups tests for starting generation and listing or retrieving generation runs.

#### `TestGenerationWorkflow.test_start_generation_success` — method · line 449

```
def test_start_generation_success(self, client, db)
```

Uses the client and database session to test starting generation successfully.

#### `TestGenerationWorkflow.test_start_generation_without_approved_outline` — method · line 464

```
def test_start_generation_without_approved_outline(self, client, db)
```

Uses the client and database session to test that generation cannot start without an approved outline.

#### `TestGenerationWorkflow.test_start_generation_with_unresolved_conflicts` — method · line 476

```
def test_start_generation_with_unresolved_conflicts(self, client, db)
```

Uses the client and database session to test that unresolved conflicts block generation.

#### `TestGenerationWorkflow.test_list_generation_runs` — method · line 501

```
def test_list_generation_runs(self, client, db)
```

Uses the client and database session to test listing a project's generation runs.

#### `TestGenerationWorkflow.test_get_generation_run_detail` — method · line 512

```
def test_get_generation_run_detail(self, client, db)
```

Uses the client and database session to test retrieving a generation run's details.

#### `TestGenerationWorkflow.test_get_nonexistent_run` — method · line 538

```
def test_get_nonexistent_run(self, client, db)
```

Uses the client and database session to test retrieving a generation run that does not exist.

### `TestTemplateAnalysis` — class · line 547

```
class TestTemplateAnalysis
```

Groups tests for template analysis, template-profile retrieval, and slide-pattern label updates.

#### `TestTemplateAnalysis.test_analyse_without_template` — method · line 551

```
def test_analyse_without_template(self, client, db)
```

Uses the client and database session to test template analysis when no template is available.

#### `TestTemplateAnalysis.test_get_template_profile_not_found` — method · line 560

```
def test_get_template_profile_not_found(self, client, db)
```

Uses the client and database session to test retrieving a template profile that does not exist.

#### `TestTemplateAnalysis.test_get_template_profile_with_data` — method · line 568

```
def test_get_template_profile_with_data(self, client, db)
```

Uses the client and database session to test retrieving a template profile that has data.

#### `TestTemplateAnalysis.test_update_pattern_label` — method · line 612

```
def test_update_pattern_label(self, client, db)
```

Uses the client and database session to test updating a detected slide-pattern label.

### `TestLayoutOverride` — class · line 644

```
class TestLayoutOverride
```

Groups tests for overriding a slide's template layout and validating layout choices.

#### `TestLayoutOverride.test_override_slide_layout` — method · line 648

```
def test_override_slide_layout(self, client, db)
```

Uses the client and database session to test overriding a slide's layout.

#### `TestLayoutOverride.test_override_with_invalid_layout` — method · line 705

```
def test_override_with_invalid_layout(self, client, db)
```

Uses the client and database session to test that an invalid layout override is rejected.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/main.py](/files/backend/app/main.py.md)

Libraries: `uuid`, `datetime`, `pytest`, `fastapi.testclient`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
