---
type: Source File
title: backend/app/services/generation_workflow.py
description: This service manages generation runs that turn an approved slide plan into generated slide content and presentation artifacts.
resource: backend/app/services/generation_workflow.py
tags:
- python
- business-logic-service
role: Business logic (service)
language: python
lines: 547
symbols: 14
source_sha256: 70a07ee273484590f27b12fff113450c0fe7e7d05a34dbab09f8c1ff6c6eee31
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This service manages generation runs that turn an approved slide plan into generated slide content and presentation artifacts.

# Functions and classes

### `create_generation_run` — function · line 59

```
def create_generation_run(db: Session, project_id: uuid.UUID, plan_id: uuid.UUID) -> GenerationRun
```

Given a database session, project UUID, and slide-plan UUID, creates and returns a queued generation run with the next project run number.

### `validate_run_prerequisites` — function · line 99

```
def validate_run_prerequisites(db: Session, project_id: uuid.UUID, plan_id: uuid.UUID) -> List[str]
```

Given a database session, project UUID, and plan UUID, returns validation errors if the plan is missing or unapproved or the project has unresolved conflicts.

### `start_generation` — function · line 136

```
def start_generation(db: Session, run_id: uuid.UUID) -> GenerationRun
```

Given a database session and run UUID, marks the run as running, sets its stage to content generation and records its start time, then returns it.

### `get_plan_items` — function · line 159

```
def get_plan_items(db: Session, plan_id: uuid.UUID) -> List[SlidePlanItem]
```

Given a database session and plan UUID, returns that plan’s slide-plan items ordered by position.

### `generate_slide_content` — function · line 175

```
def generate_slide_content(db: Session, run_id: uuid.UUID, plan_item: SlidePlanItem, template_constraints: Optional[Dict[str, Any]]=None) -> Dict[str, Any]
```

Given a database session, run UUID, slide-plan item, and optional template constraints, requests slide content from Bedrock and returns a content specification.

### `create_generated_slide` — function · line 256

```
def create_generated_slide(db: Session, run_id: uuid.UUID, plan_item: SlidePlanItem, slide_number: int, generation_specification: Dict[str, Any]) -> GeneratedSlide
```

Given a database session and generated slide data, creates and returns a generated-slide record for the run.

### `map_slide_layout` — function · line 291

```
def map_slide_layout(db: Session, plan_item_id: uuid.UUID, layout_id: uuid.UUID, pattern_id: Optional[uuid.UUID]=None, rationale: str='', confidence: float=0.8, is_override: bool=False) -> SlideLayoutMapping
```

Given a database session and generated slide, selects or records a mapping to a template layout and returns the mapping.

### `update_run_stage` — function · line 345

```
def update_run_stage(db: Session, run_id: uuid.UUID, stage: str, stage_state: Optional[Dict[str, Any]]=None) -> GenerationRun
```

Given a database session, run UUID, stage, and stage state, updates the run’s current stage and stage state.

### `complete_run` — function · line 378

```
def complete_run(db: Session, run_id: uuid.UUID) -> GenerationRun
```

Given a database session and run UUID, marks the generation run complete and records its completion state.

### `fail_run` — function · line 401

```
def fail_run(db: Session, run_id: uuid.UUID, failure_details: Dict[str, Any]) -> GenerationRun
```

Given a database session, run UUID, and failure information, marks the generation run failed and records the failure.

### `increment_retry_count` — function · line 430

```
def increment_retry_count(db: Session, run_id: uuid.UUID) -> int
```

Given a database session and run UUID, increments and returns the run’s retry count.

### `can_retry_stage` — function · line 450

```
def can_retry_stage(db: Session, run_id: uuid.UUID) -> bool
```

Given a run’s stage retry information, returns whether another retry is allowed under the configured stage retry limit.

### `get_run_with_details` — function · line 468

```
def get_run_with_details(db: Session, run_id: uuid.UUID) -> Optional[Dict[str, Any]]
```

Given a database session and run UUID, returns the run with its associated generation details, or no run if it is not found.

### `regenerate_slides` — function · line 500

```
def regenerate_slides(db: Session, run_id: uuid.UUID, stable_slide_ids: List[uuid.UUID]) -> List[GeneratedSlide]
```

Given a database session, run UUID, and slide identifiers, regenerates the requested slides and returns the regeneration result.

# Dependencies

Project files this file uses:

- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/services/bedrock_client.py](/files/backend/app/services/bedrock_client.py.md)

Libraries: `json`, `logging`, `uuid`, `datetime`, `typing`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
