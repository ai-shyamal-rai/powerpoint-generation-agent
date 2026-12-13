---
type: Source File
title: backend/app/schemas/contracts.py
description: Defines Pydantic request and response models for project, file, outline, generation, layout, pattern, and conflict API data.
resource: backend/app/schemas/contracts.py
tags:
- python
- request-response-schemas
role: Request/response schemas
language: python
lines: 492
symbols: 57
source_sha256: 22ec009b3e6ada017afbaf8fd2162965fb9b05b5e0f5793a8c735f033a3b6bf1
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Defines Pydantic request and response models for project, file, outline, generation, layout, pattern, and conflict API data.

# Functions and classes

### `_agentic_lenient_value` — function · line 13

```
def _agentic_lenient_value(cls, name, value)
```

Accepts a model class, field name, and database value and returns a compatible value when it can safely normalize common database types for response validation.

### `ProjectSettingsCreate` — class · line 62

```
class ProjectSettingsCreate(BaseModel)
```

Validates project settings input, including purpose, audience, slide-count bounds, tone, language, presentation type, topics, exclusions, and appendix preference.

### `ProjectCreate` — class · line 76

```
class ProjectCreate(BaseModel)
```

Validates project creation input containing a required name, optional description, and optional settings.

### `ConflictResolution` — class · line 83

```
class ConflictResolution(BaseModel)
```

Validates a conflict-resolution request containing a resolution type and optional selected content-unit ID or corrected value.

### `SlideOutlineItem` — class · line 90

```
class SlideOutlineItem(BaseModel)
```

Validates one outline slide, including its stable ID, position, title, key message, supporting points, evidence IDs, visual type, and proposed pattern ID.

### `OutlineUpdate` — class · line 102

```
class OutlineUpdate(BaseModel)
```

Validates an outline update containing a list of slide outline items.

### `LayoutOverride` — class · line 107

```
class LayoutOverride(BaseModel)
```

Validates a slide layout override containing a layout ID.

### `GenerationStart` — class · line 112

```
class GenerationStart(BaseModel)
```

Validates a generation-start request containing a plan ID.

### `RegenerateSlides` — class · line 117

```
class RegenerateSlides(BaseModel)
```

Validates a request containing one or more stable slide IDs to regenerate.

### `PatternCorrection` — class · line 122

```
class PatternCorrection(BaseModel)
```

Validates a corrected pattern label.

### `Project` — class · line 129

```
class Project(BaseModel)
```

Represents a project response with project identity, name, description, status, timestamps, and settings, and normalizes eligible field values before validation.

#### `Project._agentic_lenient` — method · line 143

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding Project field before Pydantic validates it.

### `ProjectList` — class · line 147

```
class ProjectList(BaseModel)
```

Represents a project-list response containing optional project items and a total count, and normalizes eligible field values before validation.

#### `ProjectList._agentic_lenient` — method · line 154

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding ProjectList field before Pydantic validates it.

### `FileAsset` — class · line 158

```
class FileAsset(BaseModel)
```

Represents a project file asset response, including its IDs and whether its role is a template or source.

### `Artifact` — class · line 172

```
class Artifact(BaseModel)
```

Represents an artifact response returned by the API.

#### `Artifact._agentic_lenient` — method · line 184

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding Artifact field before Pydantic validates it.

### `ProjectDetail` — class · line 188

```
class ProjectDetail(BaseModel)
```

Represents a detailed project response returned by the API.

#### `ProjectDetail._agentic_lenient` — method · line 196

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding ProjectDetail field before Pydantic validates it.

### `Layout` — class · line 200

```
class Layout(BaseModel)
```

Represents a presentation layout returned by the API.

#### `Layout._agentic_lenient` — method · line 213

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding Layout field before Pydantic validates it.

### `Pattern` — class · line 217

```
class Pattern(BaseModel)
```

Represents a slide pattern returned by the API.

#### `Pattern._agentic_lenient` — method · line 228

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding Pattern field before Pydantic validates it.

### `TemplateProfile` — class · line 232

```
class TemplateProfile(BaseModel)
```

Represents a template profile returned by the API.

#### `TemplateProfile._agentic_lenient` — method · line 248

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding TemplateProfile field before Pydantic validates it.

### `ContentUnit` — class · line 252

```
class ContentUnit(BaseModel)
```

Represents an extracted content unit returned by the API.

#### `ContentUnit._agentic_lenient` — method · line 268

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding ContentUnit field before Pydantic validates it.

### `ContentUnitList` — class · line 272

```
class ContentUnitList(BaseModel)
```

Represents a list response containing content units.

#### `ContentUnitList._agentic_lenient` — method · line 281

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding ContentUnitList field before Pydantic validates it.

### `ConflictEvidence` — class · line 285

```
class ConflictEvidence(BaseModel)
```

Represents evidence associated with a content conflict returned by the API.

#### `ConflictEvidence._agentic_lenient` — method · line 293

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding ConflictEvidence field before Pydantic validates it.

### `Conflict` — class · line 297

```
class Conflict(BaseModel)
```

Represents a content conflict returned by the API.

#### `Conflict._agentic_lenient` — method · line 312

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding Conflict field before Pydantic validates it.

### `ConflictList` — class · line 316

```
class ConflictList(BaseModel)
```

Represents a list response containing conflicts.

#### `ConflictList._agentic_lenient` — method · line 323

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding ConflictList field before Pydantic validates it.

### `SlideOutlineResponse` — class · line 327

```
class SlideOutlineResponse(BaseModel)
```

Represents a slide-outline response returned by the API.

#### `SlideOutlineResponse._agentic_lenient` — method · line 339

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding SlideOutlineResponse field before Pydantic validates it.

### `Outline` — class · line 343

```
class Outline(BaseModel)
```

Represents an outline response returned by the API.

#### `Outline._agentic_lenient` — method · line 355

```
def _agentic_lenient(cls, value, info)
```

Accepts a field value and validation info and normalizes the value for the corresponding Outline field before Pydantic validates it.

### `LayoutMapping` — class · line 359

```
class LayoutMapping(BaseModel)
```

Represents a mapping between slides and layouts returned by or accepted by the API.

#### `LayoutMapping._agentic_lenient` — method · line 372

```
def _agentic_lenient(cls, value, info)
```

Handles agentic lenient. Takes `value`, `info`.

### `Run` — class · line 376

```
class Run(BaseModel)
```

Request/response schema.

#### `Run._agentic_lenient` — method · line 390

```
def _agentic_lenient(cls, value, info)
```

Handles agentic lenient. Takes `value`, `info`.

### `RunList` — class · line 394

```
class RunList(BaseModel)
```

Request/response schema.

#### `RunList._agentic_lenient` — method · line 401

```
def _agentic_lenient(cls, value, info)
```

Handles agentic lenient. Takes `value`, `info`.

### `GeneratedSlideDetail` — class · line 405

```
class GeneratedSlideDetail(BaseModel)
```

Request/response schema.

#### `GeneratedSlideDetail._agentic_lenient` — method · line 416

```
def _agentic_lenient(cls, value, info)
```

Handles agentic lenient. Takes `value`, `info`.

### `QAFindingDetail` — class · line 420

```
class QAFindingDetail(BaseModel)
```

Request/response schema.

#### `QAFindingDetail._agentic_lenient` — method · line 432

```
def _agentic_lenient(cls, value, info)
```

Handles agentic lenient. Takes `value`, `info`.

### `RunDetail` — class · line 436

```
class RunDetail(BaseModel)
```

Request/response schema.

#### `RunDetail._agentic_lenient` — method · line 454

```
def _agentic_lenient(cls, value, info)
```

Handles agentic lenient. Takes `value`, `info`.

### `WorkflowStatus` — class · line 458

```
class WorkflowStatus(BaseModel)
```

Request/response schema.

#### `WorkflowStatus._agentic_lenient` — method · line 465

```
def _agentic_lenient(cls, value, info)
```

Handles agentic lenient. Takes `value`, `info`.

### `DeletionStatus` — class · line 469

```
class DeletionStatus(BaseModel)
```

Request/response schema.

#### `DeletionStatus._agentic_lenient` — method · line 476

```
def _agentic_lenient(cls, value, info)
```

Handles agentic lenient. Takes `value`, `info`.

### `ErrorResponse` — class · line 480

```
class ErrorResponse(BaseModel)
```

Request/response schema.

### `TraceabilityReport` — class · line 485

```
class TraceabilityReport(BaseModel)
```

Request/response schema.

# Dependencies

Libraries: `pydantic`, `datetime`, `typing`, `uuid`

# Related

- [Architecture overview](/architecture.md)
