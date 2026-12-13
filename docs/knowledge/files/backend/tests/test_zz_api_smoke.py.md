---
type: Source File
title: backend/tests/test_zz_api_smoke.py
description: API smoke tests, written by the pipeline (AGENTIC_SDLC_API_SMOKE).
resource: backend/tests/test_zz_api_smoke.py
tags:
- python
- tests
role: Tests
language: python
lines: 111
symbols: 8
source_sha256: f5acb9a5856fb7254bfced1b00f2e4190d073ab488faf0735bf25c53cc72eb0b
generated:
  by: agentic-sdlc/knowledge-1
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

API smoke tests, written by the pipeline (AGENTIC_SDLC_API_SMOKE).

# Functions and classes

### `_app` — function · line 22

```
def _app()
```

Handles app.

### `_routes` — function · line 26

```
def _routes()
```

Handles routes.

### `_environment_limit` — function · line 45

```
def _environment_limit(error)
```

Handles environment limit. Takes `error`.

### `_offline_connect` — function · line 58

```
def _offline_connect(real)
```

Handles offline connect. Takes `real`.

### `_blocked_lookup` — function · line 66

```
def _blocked_lookup(*_args, **_kwargs)
```

Handles blocked lookup.

### `smoke_client` — function · line 71

```
def smoke_client()
```

Handles smoke client.

### `test_the_app_imports` — function · line 90

```
def test_the_app_imports()
```

Handles test the app imports.

### `test_get_route_answers_without_a_server_error` — function · line 95

```
def test_get_route_answers_without_a_server_error(smoke_client, path)
```

Handles test get route answers without a server error. Takes `smoke_client`, `path`.

# Dependencies

Libraries: `importlib`, `socket`, `pytest`

# Related

- [Architecture overview](/architecture.md)
