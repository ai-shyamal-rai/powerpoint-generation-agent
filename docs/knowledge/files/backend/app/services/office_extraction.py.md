---
type: Source File
title: backend/app/services/office_extraction.py
description: Extracts text and assets from office documents and provides helpers for storing and summarizing extracted content.
resource: backend/app/services/office_extraction.py
tags:
- python
- business-logic-service
role: Business logic (service)
language: python
lines: 499
symbols: 6
source_sha256: 386d2dcd05b03bd5ad84dc1d8798bae1d10bbef2c0798275bb72ef6dfc2e9d6d
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Extracts text and assets from office documents and provides helpers for storing and summarizing extracted content.

# Functions and classes

### `extract_pptx_content` — function · line 42

```
def extract_pptx_content(content: bytes) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]
```

Accepts PPTX file bytes and returns content units and extracted assets, including slide text, hyperlinks, notes, images, and chart data handled by the extractor.

### `extract_docx_content` — function · line 183

```
def extract_docx_content(content: bytes) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]
```

Accepts DOCX file bytes and returns extracted content units and assets from the document.

### `create_content_unit` — function · line 316

```
def create_content_unit(db: Session, project_id: uuid.UUID, file_asset_id: uuid.UUID, unit_type: str, text_content: str, source_location: Dict[str, Any], extraction_confidence: Optional[float]=None) -> ContentUnit
```

Accepts a database session, file asset, and extracted content data to create a ContentUnit record.

### `create_extracted_asset` — function · line 355

```
def create_extracted_asset(db: Session, project_id: uuid.UUID, file_asset_id: uuid.UUID, asset_type: str, storage_key: str, source_location: Dict[str, Any], metadata: Dict[str, Any], content_unit_id: Optional[uuid.UUID]=None) -> ExtractedAsset
```

Accepts a database session, file asset, and extracted asset data to create an ExtractedAsset record.

### `extract_file_content` — function · line 396

```
def extract_file_content(db: Session, file_asset: FileAsset, content: bytes) -> Tuple[List[ContentUnit], List[ExtractedAsset]]
```

Accepts a file asset and its content and dispatches extraction according to the file type, returning extracted content units and assets.

### `get_extraction_summary` — function · line 469

```
def get_extraction_summary(db: Session, file_asset_id: uuid.UUID) -> Dict[str, Any]
```

Accepts extracted content and asset data and returns a summary of the extraction results.

# Dependencies

Project files this file uses:

- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)

Libraries: `hashlib`, `json`, `logging`, `re`, `uuid`, `typing`, `zipfile`, `io`, `os`, `sys`, `sqlalchemy.orm`

# Related

- [Architecture overview](/architecture.md)
