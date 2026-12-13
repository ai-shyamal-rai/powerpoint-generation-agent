---
type: Source File
title: backend/app/secretsmanager.py
description: 'Python module: `_sanitize_db_url`, `get_secret`, `get_bedrock_model_id`, `get_aws_region` and 1 more.'
resource: backend/app/secretsmanager.py
tags:
- python
- python-module
role: Python module
language: python
lines: 100
symbols: 5
source_sha256: ee07dfd45c2533d26e58d2c5b82aae89e050146dd0378188ae8aec2f87fb08cb
generated:
  by: agentic-sdlc/knowledge-1
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Python module: `_sanitize_db_url`, `get_secret`, `get_bedrock_model_id`, `get_aws_region` and 1 more.

# Functions and classes

### `_sanitize_db_url` — function · line 8

```
def _sanitize_db_url(url: str) -> str
```

Auto-encode special characters like @ in password if present unencoded.

### `get_secret` — function · line 21

```
def get_secret(key: str=None, default: str=None)
```

Fetch runtime credentials dynamically from AWS Secrets Manager secret "app_secrets" (region: ap-south-1).

### `get_bedrock_model_id` — function · line 75

```
def get_bedrock_model_id() -> str
```

Return the Bedrock model configured in the shared app_secrets secret.

### `get_aws_region` — function · line 79

```
def get_aws_region() -> str
```

Return the AWS region configured for the generated application.

### `get_database_url` — function · line 83

```
def get_database_url() -> str
```

Build the PostgreSQL URL from the canonical app_secrets DB_* keys.

# Dependencies

Libraries: `os`, `json`, `logging`, `urllib.parse`

# Related

- [Architecture overview](/architecture.md)
