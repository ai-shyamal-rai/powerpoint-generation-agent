---
type: Source File
title: backend/app/models/entities.py
description: Defines SQLAlchemy models for project configuration, uploaded and extracted content, slide generation, and output artifacts.
resource: backend/app/models/entities.py
tags:
- python
- database-models
role: Database models
language: python
lines: 386
symbols: 19
source_sha256: f90059f5ee6502e3440e43be05df4fff7ba22519ca103439bb0d2b4dbf9d9dea
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Defines SQLAlchemy models for project configuration, uploaded and extracted content, slide generation, and output artifacts.

# Functions and classes

### `Project` — class · line 40

```
class Project(Base)
```

Represents a presentation project with its name, description, status, timestamps, deletion status, and relationships to its settings and project data.

### `ProjectSettings` — class · line 62

```
class ProjectSettings(Base)
```

Stores a project's presentation preferences and limits, including purpose, audience, slide-count range, language, topics, exclusions, and retention settings.

### `FileAsset` — class · line 84

```
class FileAsset(Base)
```

Represents a file uploaded to a project, storing its role, filename, format, size, hash, storage key, processing status, warnings, and related extracted data.

### `TemplateProfile` — class · line 105

```
class TemplateProfile(Base)
```

Stores profile metadata extracted from a project's template file, including slide dimensions, theme metadata, master metadata, and design constraints.

### `TemplateLayout` — class · line 126

```
class TemplateLayout(Base)
```

Represents a layout identified in a presentation template for use in describing or selecting slide designs.

### `SlidePattern` — class · line 141

```
class SlidePattern(Base)
```

Represents a slide pattern identified from a presentation template for use in describing slide structure.

### `ContentUnit` — class · line 158

```
class ContentUnit(Base)
```

Represents a unit of extracted source content associated with a project and file, available for search and topic assignment.

### `ExtractedAsset` — class · line 181

```
class ExtractedAsset(Base)
```

Represents an asset extracted from a project file and linked to its source file.

### `Topic` — class · line 197

```
class Topic(Base)
```

Represents a topic associated with a project for organizing extracted content.

### `ContentUnitTopic` — class · line 209

```
class ContentUnitTopic(Base)
```

Represents the association between a content unit and a topic.

### `Conflict` — class · line 220

```
class Conflict(Base)
```

Represents a conflict recorded for a project between pieces of extracted content or their interpretations.

### `SlidePlan` — class · line 237

```
class SlidePlan(Base)
```

Represents a planned presentation structure for a project, composed of slide-plan items.

### `SlidePlanItem` — class · line 252

```
class SlidePlanItem(Base)
```

Represents an individual planned slide within a slide plan.

### `SlideLayoutMapping` — class · line 272

```
class SlideLayoutMapping(Base)
```

Represents a mapping between a planned slide and a template layout.

### `GenerationRun` — class · line 289

```
class GenerationRun(Base)
```

Represents a presentation-generation run for a project, including its generated slides and outputs.

### `GeneratedSlide` — class · line 317

```
class GeneratedSlide(Base)
```

Represents a slide produced during a generation run.

### `SourceCitation` — class · line 335

```
class SourceCitation(Base)
```

Represents a citation linking generated presentation content to its source.

### `OutputArtifact` — class · line 354

```
class OutputArtifact(Base)
```

Represents an output produced for a project, such as a generated presentation or traceability report.

### `QAFinding` — class · line 372

```
class QAFinding(Base)
```

Represents a quality-assurance finding associated with generated presentation content.

# Dependencies

Project files this file uses:

- [backend/app/database.py](/files/backend/app/database.py.md)

Libraries: `uuid`, `datetime`, `os`, `sys`, `sqlalchemy`, `sqlalchemy.dialects.postgresql`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
