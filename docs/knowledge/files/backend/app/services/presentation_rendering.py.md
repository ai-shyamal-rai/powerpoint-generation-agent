---
type: Source File
title: backend/app/services/presentation_rendering.py
description: This file provides service functions for generating presentation XML and PowerPoint artifacts and for handling rendering-related traceability and slide previews.
resource: backend/app/services/presentation_rendering.py
tags:
- python
- business-logic-service
role: Business logic (service)
language: python
lines: 445
symbols: 15
source_sha256: b8e636a005a063ff5a75e0562ce9ae68f8cea888f5fb1991e53bb25ccda2d52b
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This file provides service functions for generating presentation XML and PowerPoint artifacts and for handling rendering-related traceability and slide previews.

# Functions and classes

### `generate_slide_xml` — function · line 50

```
def generate_slide_xml(slide_number: int, title: str, body_text: str, bullet_points: List[str], notes: Optional[str]=None, layout_index: int=1) -> str
```

Accepts a slide number, title, body text, bullet points, optional notes, and layout index, and returns slide XML containing the escaped title, body text, and bullet points.

### `_escape_xml` — function · line 123

```
def _escape_xml(text: str) -> str
```

Accepts text and returns it with XML-special characters escaped.

### `generate_content_types_xml` — function · line 136

```
def generate_content_types_xml() -> str
```

Takes no arguments and returns the static `[Content_Types].xml` content used by a PowerPoint package.

### `generate_presentation_xml` — function · line 151

```
def generate_presentation_xml(slide_count: int) -> str
```

Accepts a slide count and returns `presentation.xml` content with a slide ID entry for each slide.

### `generate_rels_xml` — function · line 167

```
def generate_rels_xml(slide_count: int) -> str
```

Returns XML relationship data for a presentation package; its parameters and exact relationship entries are not shown in the provided excerpt.

### `generate_presentation_rels_xml` — function · line 175

```
def generate_presentation_rels_xml(slide_count: int) -> str
```

Returns XML relationship data for a presentation; its parameters and exact relationship entries are not shown in the provided excerpt.

### `generate_slide_master_xml` — function · line 190

```
def generate_slide_master_xml() -> str
```

Returns slide-master XML for a presentation; its parameters and exact XML content are not shown in the provided excerpt.

### `generate_slide_layout_xml` — function · line 199

```
def generate_slide_layout_xml() -> str
```

Returns slide-layout XML for a presentation; its parameters and exact XML content are not shown in the provided excerpt.

### `generate_theme_xml` — function · line 207

```
def generate_theme_xml() -> str
```

Returns theme XML for a presentation; its parameters and exact XML content are not shown in the provided excerpt.

### `generate_pptx` — function · line 215

```
def generate_pptx(slides: List[Dict[str, Any]], project_name: str='Presentation') -> bytes
```

Generates a PowerPoint presentation artifact; its inputs and exact return value are not shown in the provided excerpt.

### `render_presentation` — function · line 264

```
def render_presentation(db: Session, run_id: uuid.UUID, project_name: str='Presentation') -> Optional[OutputArtifact]
```

Renders a presentation; its inputs and exact return value are not shown in the provided excerpt.

### `generate_traceability_report` — function · line 322

```
def generate_traceability_report(db: Session, run_id: uuid.UUID, project_id: uuid.UUID) -> Dict[str, Any]
```

Generates a traceability report; its inputs and exact return value are not shown in the provided excerpt.

### `store_traceability_report` — function · line 381

```
def store_traceability_report(db: Session, run_id: uuid.UUID, project_id: uuid.UUID, project_name: str='Presentation') -> Optional[OutputArtifact]
```

Stores a traceability report; its inputs and exact return value are not shown in the provided excerpt.

### `compute_content_hash` — function · line 416

```
def compute_content_hash(content: bytes) -> str
```

Computes a hash for content; its input format and exact returned hash representation are not shown in the provided excerpt.

### `update_slide_preview` — function · line 421

```
def update_slide_preview(db: Session, slide_id: uuid.UUID, preview_key: str) -> Optional[GeneratedSlide]
```

Updates a slide preview; its inputs and exact return value are not shown in the provided excerpt.

# Dependencies

Project files this file uses:

- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/services/artifact_storage.py](/files/backend/app/services/artifact_storage.py.md)

Libraries: `hashlib`, `json`, `logging`, `os`, `uuid`, `datetime`, `typing`, `zipfile`, `io`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
