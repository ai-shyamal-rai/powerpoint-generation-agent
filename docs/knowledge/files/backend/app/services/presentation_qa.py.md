---
type: Source File
title: backend/app/services/presentation_qa.py
description: This service checks generated slides and output artifacts for presentation quality issues and stores QA findings for generation runs.
resource: backend/app/services/presentation_qa.py
tags:
- python
- business-logic-service
role: Business logic (service)
language: python
lines: 567
symbols: 11
source_sha256: e981e177c83a2ae0828cb43cce3562ab3330080f0984d7745ed9ff6135c97e54
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This service checks generated slides and output artifacts for presentation quality issues and stores QA findings for generation runs.

# Functions and classes

### `create_qa_finding` — function · line 56

```
def create_qa_finding(db: Session, run_id: uuid.UUID, category: str, severity: str, message: str, generated_slide_id: Optional[uuid.UUID]=None, details: Optional[Dict[str, Any]]=None) -> QAFinding
```

Given a database session, run UUID, category, severity, message, and optional slide UUID and diagnostic details, creates and returns a QA finding.

### `check_slide_completeness` — function · line 98

```
def check_slide_completeness(db: Session, run_id: uuid.UUID, slide: GeneratedSlide) -> List[QAFinding]
```

Given a database session, run UUID, and generated slide, creates and returns findings for a missing or too-short title or absent body content.

### `check_text_overflow` — function · line 150

```
def check_text_overflow(db: Session, run_id: uuid.UUID, slide: GeneratedSlide) -> List[QAFinding]
```

Given a database session, run UUID, and generated slide, creates and returns findings when slide text exceeds the configured character or bullet-count limits.

### `check_title_length` — function · line 213

```
def check_title_length(db: Session, run_id: uuid.UUID, slide: GeneratedSlide) -> List[QAFinding]
```

Given a database session, run UUID, and generated slide, checks its title against the configured length limits and returns any findings.

### `check_content_grounding` — function · line 249

```
def check_content_grounding(db: Session, run_id: uuid.UUID, slide: GeneratedSlide, evidence_ids: List[uuid.UUID]) -> List[QAFinding]
```

Given a database session, run UUID, and generated slide, checks whether its content is supported by source material and returns any findings.

### `run_slide_qa` — function · line 288

```
def run_slide_qa(db: Session, run_id: uuid.UUID, slide: GeneratedSlide, evidence_ids: Optional[List[uuid.UUID]]=None) -> List[QAFinding]
```

Given a database session, run UUID, and generated slide, runs the slide-level quality checks and returns their findings.

### `run_package_qa` — function · line 318

```
def run_package_qa(db: Session, run_id: uuid.UUID, slides: List[GeneratedSlide]) -> List[QAFinding]
```

Given a database session and run UUID, checks the run’s output package and returns package-level QA findings.

### `run_full_qa` — function · line 392

```
def run_full_qa(db: Session, run_id: uuid.UUID, evidence_map: Optional[Dict[uuid.UUID, List[uuid.UUID]]]=None) -> Dict[str, Any]
```

Given a database session and run UUID, runs the applicable slide and package checks and returns the QA findings.

### `get_qa_findings_for_run` — function · line 461

```
def get_qa_findings_for_run(db: Session, run_id: uuid.UUID, severity_filter: Optional[str]=None, category_filter: Optional[str]=None) -> List[QAFinding]
```

Given a database session and run UUID, returns the QA findings associated with that run.

### `get_qa_summary` — function · line 490

```
def get_qa_summary(db: Session, run_id: uuid.UUID) -> Dict[str, Any]
```

Given a database session and run UUID, returns a summary of that run’s QA findings.

### `check_artifact_integrity` — function · line 518

```
def check_artifact_integrity(db: Session, artifact_id: uuid.UUID, content: bytes) -> Dict[str, Any]
```

Given a database session and output artifact, checks its integrity and returns any resulting QA findings.

# Dependencies

Project files this file uses:

- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)

Libraries: `logging`, `uuid`, `datetime`, `typing`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
