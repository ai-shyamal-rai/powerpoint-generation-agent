---
type: Source File
title: backend/app/services/template_analysis.py
description: This service extracts PowerPoint template structure and manages the resulting template profiles, layouts, and slide patterns.
resource: backend/app/services/template_analysis.py
tags:
- python
- business-logic-service
role: Business logic (service)
language: python
lines: 472
symbols: 11
source_sha256: c33fd8cda55717e6b951783f90dc7851989edd8cbef5fe72ae4fdf519716102a
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This service extracts PowerPoint template structure and manages the resulting template profiles, layouts, and slide patterns.

# Functions and classes

### `extract_pptx_structure` — function · line 50

```
def extract_pptx_structure(content: bytes) -> Dict[str, Any]
```

Given PPTX bytes, extracts presentation dimensions, theme information, masters, layouts, placeholders, and slide structure into a dictionary.

### `detect_patterns` — function · line 163

```
def detect_patterns(structure: Dict[str, Any]) -> List[Dict[str, Any]]
```

Given extracted slide structure, identifies recurring slide patterns and returns them as pattern data.

### `create_template_profile` — function · line 222

```
def create_template_profile(db: Session, file_asset: FileAsset, content: bytes) -> TemplateProfile
```

Given a database session and template file information, creates and returns a template profile from the analyzed presentation structure.

### `get_template_profile` — function · line 298

```
def get_template_profile(db: Session, project_id: uuid.UUID) -> Optional[TemplateProfile]
```

Given a database session and template or project identifier, returns the corresponding template profile if one exists.

### `get_template_layouts` — function · line 314

```
def get_template_layouts(db: Session, profile_id: uuid.UUID) -> List[TemplateLayout]
```

Given a database session and template-profile UUID, returns the layouts associated with that profile.

### `get_slide_patterns` — function · line 330

```
def get_slide_patterns(db: Session, profile_id: uuid.UUID) -> List[SlidePattern]
```

Given a database session and template-profile UUID, returns the slide patterns associated with that profile.

### `update_pattern_label` — function · line 346

```
def update_pattern_label(db: Session, pattern_id: uuid.UUID, corrected_label: str) -> Optional[SlidePattern]
```

Given a database session, pattern UUID, and label, updates the pattern label and returns the updated pattern.

### `get_layout_by_id` — function · line 373

```
def get_layout_by_id(db: Session, layout_id: uuid.UUID) -> Optional[TemplateLayout]
```

Given a database session and layout UUID, returns the matching template layout if it exists.

### `get_pattern_by_id` — function · line 387

```
def get_pattern_by_id(db: Session, pattern_id: uuid.UUID) -> Optional[SlidePattern]
```

Given a database session and pattern UUID, returns the matching slide pattern if it exists.

### `analyze_template` — function · line 401

```
def analyze_template(db: Session, file_asset_id: uuid.UUID, content: bytes) -> Optional[TemplateProfile]
```

Given a database session and template file, analyzes its PowerPoint structure and stores the resulting profile data.

### `get_profile_summary` — function · line 445

```
def get_profile_summary(db: Session, profile_id: uuid.UUID) -> Dict[str, Any]
```

Given a template profile, returns a summary of its analyzed template information.

# Dependencies

Project files this file uses:

- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)

Libraries: `hashlib`, `json`, `logging`, `re`, `uuid`, `datetime`, `typing`, `zipfile`, `io`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
