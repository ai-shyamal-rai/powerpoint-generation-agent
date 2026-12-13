---
type: Source File
title: backend/tests/test_generation_service_regressions.py
description: 'Tests: `test_extracted_asset_metadata_keeps_database_column_name`, `test_generate_text_adapts_bedrock_response`.'
resource: backend/tests/test_generation_service_regressions.py
tags:
- python
- tests
role: Tests
language: python
lines: 41
symbols: 2
source_sha256: 6aa63a63b5557c1d760d3707b601b2c9786e6c6e21fc5764db8f864abf5b9134
generated:
  by: agentic-sdlc/knowledge-1
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Tests: `test_extracted_asset_metadata_keeps_database_column_name`, `test_generate_text_adapts_bedrock_response`.

# Functions and classes

### `test_extracted_asset_metadata_keeps_database_column_name` — function · line 7

```
def test_extracted_asset_metadata_keeps_database_column_name()
```

Handles test extracted asset metadata keeps database column name.

### `test_generate_text_adapts_bedrock_response` — function · line 12

```
def test_generate_text_adapts_bedrock_response(monkeypatch)
```

Handles test generate text adapts bedrock response. Takes `monkeypatch`.

# Dependencies

Project files this file uses:

- [backend/app/models/entities.py](/files/backend/app/models/entities.py.md)
- [backend/app/services/__init__.py](/files/backend/app/services/__init__.py.md)

Libraries: `pytest`

# Related

- [Architecture overview](/architecture.md)
