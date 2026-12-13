---
type: Source File
title: backend/tests/test_acceptance_journeys.py
description: Provides acceptance tests and database helpers for project setup, file processing, outlining, generation, and deletion API journeys.
resource: backend/tests/test_acceptance_journeys.py
tags:
- python
- tests
role: Tests
language: python
lines: 678
symbols: 40
source_sha256: 0551e8f71b9974cb6935253c1bf39a644f6fb60ae045a96ee7b0bd68f0087865
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Provides acceptance tests and database helpers for project setup, file processing, outlining, generation, and deletion API journeys.

# Functions and classes

### `client` — function · line 46

```
def client()
```

Provides a module-scoped FastAPI TestClient for making API requests in the acceptance tests.

### `test_application_startup_completes` — function · line 50

```
def test_application_startup_completes()
```

Checks that entering the FastAPI TestClient context completes application startup.

### `db` — function · line 57

```
def db()
```

Provides a SQLAlchemy SessionLocal session to a test and closes it afterward.

### `create_test_project` — function · line 65

```
def create_test_project(db: Session, name: str='Test Project') -> Project
```

Accepts a database session and optional name, creates a project with setup status and English settings, and returns the Project model.

### `create_test_file_asset` — function · line 86

```
def create_test_file_asset(db: Session, project_id: uuid.UUID, role: str='source') -> FileAsset
```

Accepts a session, project ID, and optional role, creates a sample PPTX FileAsset, and returns it.

### `create_test_template_profile` — function · line 104

```
def create_test_template_profile(db: Session, file_asset_id: uuid.UUID, project_id: uuid.UUID) -> TemplateProfile
```

Accepts a session, file-asset ID, and project ID, creates a completed template profile with a layout and detected pattern, and returns the profile.

### `create_test_content_unit` — function · line 139

```
def create_test_content_unit(db: Session, project_id: uuid.UUID, file_asset_id: uuid.UUID) -> ContentUnit
```

Accepts a session, project ID, and file-asset ID, creates a sample paragraph ContentUnit with a slide source location, and returns it.

### `create_test_conflict` — function · line 154

```
def create_test_conflict(db: Session, project_id: uuid.UUID) -> Conflict
```

Accepts a session and project ID, creates an unresolved numeric-discrepancy Conflict, and returns it.

### `create_test_slide_plan` — function · line 169

```
def create_test_slide_plan(db: Session, project_id: uuid.UUID, status: str='draft') -> SlidePlan
```

Accepts a session, project ID, and optional status, creates a version-one SlidePlan with an Introduction item, and returns the plan.

### `create_test_generation_run` — function · line 195

```
def create_test_generation_run(db: Session, project_id: uuid.UUID, plan_id: uuid.UUID) -> GenerationRun
```

Accepts a session, project ID, and plan ID, creates a completed GenerationRun, and returns it.

### `TestProjectCreationJourney` — class · line 210

```
class TestProjectCreationJourney
```

Groups acceptance tests for creating projects and validating required names and project settings.

#### `TestProjectCreationJourney.test_create_project_with_name_success` — method · line 214

```
def test_create_project_with_name_success(self, client: TestClient, db: Session)
```

Uses the client and database session to test creating a project with a supplied name.

#### `TestProjectCreationJourney.test_create_project_without_name_fails` — method · line 231

```
def test_create_project_without_name_fails(self, client: TestClient)
```

Uses the client and database session to test that project creation without a name fails.

#### `TestProjectCreationJourney.test_create_project_with_settings` — method · line 246

```
def test_create_project_with_settings(self, client: TestClient, db: Session)
```

Uses the client and database session to test project creation with settings.

### `TestProjectStatusAndViewJourney` — class · line 269

```
class TestProjectStatusAndViewJourney
```

Groups acceptance tests for project-list status and project-detail output views.

#### `TestProjectStatusAndViewJourney.test_list_projects_shows_status_and_time` — method · line 273

```
def test_list_projects_shows_status_and_time(self, client: TestClient, db: Session)
```

Uses the client and database session to test that the project list displays project status and time information.

#### `TestProjectStatusAndViewJourney.test_project_detail_shows_empty_outputs` — method · line 298

```
def test_project_detail_shows_empty_outputs(self, client: TestClient, db: Session)
```

Uses the client and database session to test that project detail displays empty outputs when none exist.

### `TestFileUploadJourney` — class · line 312

```
class TestFileUploadJourney
```

Groups acceptance tests for uploading project templates and source files and rejecting unsupported formats.

#### `TestFileUploadJourney.test_upload_valid_pptx_template` — method · line 316

```
def test_upload_valid_pptx_template(self, client: TestClient, db: Session)
```

Uses the client and database session to test uploading a valid PPTX template.

#### `TestFileUploadJourney.test_upload_valid_docx_source` — method · line 344

```
def test_upload_valid_docx_source(self, client: TestClient, db: Session)
```

Uses the client and database session to test uploading a valid DOCX source file.

#### `TestFileUploadJourney.test_upload_unsupported_format_rejected` — method · line 371

```
def test_upload_unsupported_format_rejected(self, client: TestClient, db: Session)
```

Uses the client and database session to test that an unsupported upload format is rejected.

### `TestTemplateAnalysisJourney` — class · line 386

```
class TestTemplateAnalysisJourney
```

Groups acceptance tests for analyzing a project template and producing its profile.

#### `TestTemplateAnalysisJourney.test_template_analysis_produces_profile` — method · line 390

```
def test_template_analysis_produces_profile(self, client: TestClient, db: Session)
```

Uses the client and database session to test that template analysis produces a template profile.

### `TestPatternCorrectionJourney` — class · line 412

```
class TestPatternCorrectionJourney
```

Groups acceptance tests for previewing detected slide patterns and correcting a pattern label.

#### `TestPatternCorrectionJourney.test_preview_detected_patterns` — method · line 416

```
def test_preview_detected_patterns(self, client: TestClient, db: Session)
```

Uses the client and database session to test previewing the detected template patterns.

#### `TestPatternCorrectionJourney.test_correct_pattern_label` — method · line 433

```
def test_correct_pattern_label(self, client: TestClient, db: Session)
```

Uses the client and database session to test updating a detected pattern's label.

### `TestContentExtractionJourney` — class · line 464

```
class TestContentExtractionJourney
```

Groups acceptance tests for extracted source content and searching content units.

#### `TestContentExtractionJourney.test_extracted_content_has_source_locations` — method · line 468

```
def test_extracted_content_has_source_locations(self, client: TestClient, db: Session)
```

Uses the client and database session to test that extracted content includes source-location data.

#### `TestContentExtractionJourney.test_search_content_units` — method · line 487

```
def test_search_content_units(self, client: TestClient, db: Session)
```

Uses the client and database session to test searching extracted content units.

### `TestConflictResolutionJourney` — class · line 523

```
class TestConflictResolutionJourney
```

Groups acceptance tests for listing conflicts and resolving one by selecting a source.

#### `TestConflictResolutionJourney.test_list_conflicts` — method · line 527

```
def test_list_conflicts(self, client: TestClient, db: Session)
```

Uses the client and database session to test listing project conflicts.

#### `TestConflictResolutionJourney.test_resolve_conflict_select_source` — method · line 556

```
def test_resolve_conflict_select_source(self, client: TestClient, db: Session)
```

Uses the client and database session to test resolving a conflict by selecting a source.

### `TestOutlineJourney` — class · line 578

```
class TestOutlineJourney
```

Groups acceptance tests for creating and approving a project outline.

#### `TestOutlineJourney.test_create_outline` — method · line 582

```
def test_create_outline(self, client: TestClient, db: Session)
```

Uses the client and database session to test creating a project outline.

#### `TestOutlineJourney.test_approve_outline` — method · line 611

```
def test_approve_outline(self, client: TestClient, db: Session)
```

Uses the client and database session to test approving a project outline.

### `TestGenerationJourney` — class · line 625

```
class TestGenerationJourney
```

Groups acceptance tests for starting generation and enforcing outline approval.

#### `TestGenerationJourney.test_start_generation` — method · line 629

```
def test_start_generation(self, client: TestClient, db: Session)
```

Uses the client and database session to test starting generation for a project.

#### `TestGenerationJourney.test_generation_blocked_by_unapproved_outline` — method · line 646

```
def test_generation_blocked_by_unapproved_outline(self, client: TestClient, db: Session)
```

Uses the client and database session to test that generation is blocked when the outline is not approved.

### `TestDeletionJourney` — class · line 660

```
class TestDeletionJourney
```

Groups acceptance tests for requesting deletion of a project.

#### `TestDeletionJourney.test_request_project_deletion` — method · line 664

```
def test_request_project_deletion(self, client: TestClient, db: Session)
```

Uses the client and database session to test requesting project deletion.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/main.py](/files/backend/app/main.py.md)

Libraries: `io`, `uuid`, `datetime`, `pytest`, `fastapi.testclient`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
