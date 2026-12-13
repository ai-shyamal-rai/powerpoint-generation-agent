---
type: Source File
title: backend/app/services/content_intelligence.py
description: This service analyzes project content units to identify duplicates, conflicting claims, relevance, topics, and searchable content.
resource: backend/app/services/content_intelligence.py
tags:
- python
- business-logic-service
role: Business logic (service)
language: python
lines: 439
symbols: 9
source_sha256: 5b52330aac42018454663c50450997776e6ae528fbcd31eceb243d0c6dc9e8e4
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This service analyzes project content units to identify duplicates, conflicting claims, relevance, topics, and searchable content.

# Functions and classes

### `extract_text_hash` — function · line 44

```
def extract_text_hash(text: str) -> str
```

Given text, normalizes whitespace and case and returns its SHA-256 hash.

### `calculate_text_similarity` — function · line 50

```
def calculate_text_similarity(text1: str, text2: str) -> float
```

Given two strings, returns their word-set Jaccard similarity as a float, or zero when either has no usable words.

### `detect_duplicates` — function · line 71

```
def detect_duplicates(db: Session, project_id: uuid.UUID) -> List[Dict[str, Any]]
```

Given a database session and project UUID, groups sufficiently long content units whose word-set similarity meets the duplicate threshold, updates their duplicate-group IDs, and returns the groups.

### `detect_conflicts` — function · line 130

```
def detect_conflicts(db: Session, project_id: uuid.UUID) -> List[Conflict]
```

Given a database session and project UUID, checks numeric content in table, chart, and metric units for differing values and returns detected conflict records.

### `classify_content_relevance` — function · line 221

```
def classify_content_relevance(db: Session, project_id: uuid.UUID, purpose: Optional[str]=None, audience: Optional[str]=None) -> List[ContentUnit]
```

Given content and a target context, classifies how relevant the content is and returns the classification.

### `assign_topics` — function · line 272

```
def assign_topics(db: Session, project_id: uuid.UUID, content_unit_id: uuid.UUID, topic_ids: List[uuid.UUID], confidence: Optional[float]=None) -> List[ContentUnitTopic]
```

Given a database session and content unit, assigns topics to that unit and returns the topic assignment result.

### `search_content_units` — function · line 318

```
def search_content_units(db: Session, project_id: uuid.UUID, query: Optional[str]=None, file_asset_id: Optional[uuid.UUID]=None, location: Optional[str]=None, topic_id: Optional[uuid.UUID]=None, offset: int=0, limit: int=25) -> Tuple[List[ContentUnit], int]
```

Given a database session, project UUID, and search criteria, returns matching content units.

### `get_content_unit_with_topics` — function · line 368

```
def get_content_unit_with_topics(db: Session, content_unit_id: uuid.UUID) -> Optional[Dict[str, Any]]
```

Given a database session and content-unit UUID, returns that content unit with its associated topics if it exists.

### `resolve_conflict` — function · line 402

```
def resolve_conflict(db: Session, conflict_id: uuid.UUID, resolution_type: str, content_unit_id: Optional[uuid.UUID]=None, corrected_value: Optional[str]=None) -> Optional[Conflict]
```

Given a database session, conflict UUID, and resolution information, updates the conflict resolution and returns the updated conflict.

# Dependencies

Project files this file uses:

- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)

Libraries: `hashlib`, `logging`, `re`, `uuid`, `datetime`, `typing`, `os`, `sys`, `sqlalchemy`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
