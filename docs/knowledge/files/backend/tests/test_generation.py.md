---
type: Source File
title: backend/tests/test_generation.py
description: Provides API tests and database helpers for generation-run creation, listing, details, slide regeneration, artifacts, and layout mapping.
resource: backend/tests/test_generation.py
tags:
- python
- tests
role: Tests
language: python
lines: 518
symbols: 29
source_sha256: 2c0ac3c64a9e9bb681f9c1e15a4c47e0ce6e83fe3f91b8e2e73228dc863e5645
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Provides API tests and database helpers for generation-run creation, listing, details, slide regeneration, artifacts, and layout mapping.

# Functions and classes

### `client` — function · line 44

```
def client()
```

Provides a module-scoped FastAPI TestClient for making API requests in the generation tests.

### `db` — function · line 49

```
def db()
```

Provides a SQLAlchemy SessionLocal session to a test and closes it afterward.

### `create_test_project` — function · line 57

```
def create_test_project(db: Session, name: str='Generation Test Project') -> Project
```

Accepts a database session and optional name, creates a project with setup status and settings, and returns the Project model.

### `create_test_file_asset` — function · line 74

```
def create_test_file_asset(db: Session, project_id: uuid.UUID, role: str='template') -> FileAsset
```

Accepts a session, project ID, and optional role, creates a sample PPTX FileAsset, and returns it.

### `create_test_template_profile` — function · line 92

```
def create_test_template_profile(db: Session, file_asset_id: uuid.UUID, project_id: uuid.UUID) -> TemplateProfile
```

Accepts a session, file-asset ID, and project ID, creates a completed TemplateProfile with a title-slide layout, and returns the profile.

### `create_test_slide_plan` — function · line 118

```
def create_test_slide_plan(db: Session, project_id: uuid.UUID, status: str='draft') -> SlidePlan
```

Accepts a session, project ID, and optional status, creates a version-one SlidePlan with three slide items, and returns the plan.

### `create_test_generation_run` — function · line 145

```
def create_test_generation_run(db: Session, project_id: uuid.UUID, plan_id: uuid.UUID, status: str='complete') -> GenerationRun
```

Accepts a session, project ID, plan ID, and optional status, creates a GenerationRun with a corresponding current stage, and returns it.

### `create_test_generated_slide` — function · line 165

```
def create_test_generated_slide(db: Session, run_id: uuid.UUID, plan_item_id: uuid.UUID, stable_slide_id: uuid.UUID, slide_number: int) -> GeneratedSlide
```

Accepts a session, run ID, plan-item ID, stable slide ID, and slide number, creates a GeneratedSlide with a sample generation specification, and returns it.

### `TestGenerationRunCreation` — class · line 190

```
class TestGenerationRunCreation
```

Groups tests for starting generation with valid and invalid project prerequisites.

#### `TestGenerationRunCreation.test_start_generation_with_approved_outline` — method · line 194

```
def test_start_generation_with_approved_outline(self, client: TestClient, db: Session)
```

Uses the client and database session to test starting a generation run for an approved outline.

#### `TestGenerationRunCreation.test_start_generation_blocked_by_draft_outline` — method · line 212

```
def test_start_generation_blocked_by_draft_outline(self, client: TestClient, db: Session)
```

Uses the client and database session to test that a draft outline blocks generation.

#### `TestGenerationRunCreation.test_start_generation_blocked_by_unresolved_conflicts` — method · line 228

```
def test_start_generation_blocked_by_unresolved_conflicts(self, client: TestClient, db: Session)
```

Uses the client and database session to test that unresolved conflicts block generation.

#### `TestGenerationRunCreation.test_start_generation_nonexistent_plan` — method · line 254

```
def test_start_generation_nonexistent_plan(self, client: TestClient, db: Session)
```

Uses the client and database session to test starting generation with a plan that does not exist.

### `TestGenerationRunListing` — class · line 269

```
class TestGenerationRunListing
```

Groups tests for listing generation runs.

#### `TestGenerationRunListing.test_list_generation_runs` — method · line 273

```
def test_list_generation_runs(self, client: TestClient, db: Session)
```

Uses the client and database session to test listing existing generation runs.

#### `TestGenerationRunListing.test_list_generation_runs_empty` — method · line 293

```
def test_list_generation_runs_empty(self, client: TestClient, db: Session)
```

Uses the client and database session to test listing generation runs when none exist.

### `TestGenerationRunDetail` — class · line 306

```
class TestGenerationRunDetail
```

Groups tests for retrieving generation-run details.

#### `TestGenerationRunDetail.test_get_generation_run_detail` — method · line 310

```
def test_get_generation_run_detail(self, client: TestClient, db: Session)
```

Uses the client and database session to test retrieving an existing generation run's details.

#### `TestGenerationRunDetail.test_get_generation_run_not_found` — method · line 336

```
def test_get_generation_run_not_found(self, client: TestClient, db: Session)
```

Uses the client and database session to test retrieving a generation run that does not exist.

### `TestSlideRegeneration` — class · line 348

```
class TestSlideRegeneration
```

Groups tests for regenerating selected slides and checking when regeneration is blocked.

#### `TestSlideRegeneration.test_regenerate_selected_slides` — method · line 352

```
def test_regenerate_selected_slides(self, client: TestClient, db: Session)
```

Uses the client and database session to test regenerating selected slides in a run.

#### `TestSlideRegeneration.test_regenerate_nonexistent_slides` — method · line 377

```
def test_regenerate_nonexistent_slides(self, client: TestClient, db: Session)
```

Uses the client and database session to test requesting regeneration for slides that do not exist.

#### `TestSlideRegeneration.test_regenerate_on_running_run_blocked` — method · line 394

```
def test_regenerate_on_running_run_blocked(self, client: TestClient, db: Session)
```

Uses the client and database session to test that slide regeneration is blocked while a run is running.

### `TestOutputArtifacts` — class · line 418

```
class TestOutputArtifacts
```

Groups tests for retrieving generation-run artifacts and downloading artifacts before they are ready.

#### `TestOutputArtifacts.test_get_run_artifacts` — method · line 422

```
def test_get_run_artifacts(self, client: TestClient, db: Session)
```

Uses the client and database session to test retrieving artifacts for a generation run.

#### `TestOutputArtifacts.test_download_not_ready_artifact` — method · line 450

```
def test_download_not_ready_artifact(self, client: TestClient, db: Session)
```

Uses the client and database session to test that an artifact that is not ready cannot be downloaded.

### `TestLayoutMapping` — class · line 474

```
class TestLayoutMapping
```

Groups tests for overriding slide layouts during generation workflows.

#### `TestLayoutMapping.test_override_slide_layout` — method · line 478

```
def test_override_slide_layout(self, client: TestClient, db: Session)
```

Uses the client and database session to test overriding a slide's layout.

#### `TestLayoutMapping.test_override_with_invalid_layout` — method · line 502

```
def test_override_with_invalid_layout(self, client: TestClient, db: Session)
```

Uses the client and database session to test that an invalid slide-layout override is rejected.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)
- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/main.py](/files/backend/app/main.py.md)

Libraries: `uuid`, `datetime`, `pytest`, `fastapi.testclient`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
