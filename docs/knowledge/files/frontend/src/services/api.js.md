---
type: Source File
title: frontend/src/services/api.js
description: This file defines frontend API operations for projects, uploaded files, templates, content, conflicts, outlines, generation runs, and downloadable artifacts.
resource: frontend/src/services/api.js
tags:
- javascript
- api-client
role: API client
language: javascript
lines: 105
symbols: 3
source_sha256: 4b161ee5c3580c4451ca9d650133c8da943759b8cd1884653266cd1b32047124
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This file defines frontend API operations for projects, uploaded files, templates, content, conflicts, outlines, generation runs, and downloadable artifacts.

# Functions and classes

### `request` — function · line 3

```
async function request(path, options = {})
```

Accepts an API-relative path and fetch options, sends the request under `/api`, returns the response or null for HTTP 204, and throws an Error for unsuccessful responses.

### `jsonRequest` — function · line 22

```
async function jsonRequest(path, method = 'GET', body)
```

Accepts a path, HTTP method, and optional body; sends JSON when a body is supplied and returns the response JSON.

### `projectPath` — function · line 32

```
const projectPath = (projectId) =>
```

Accepts a project ID and returns its URL path with the ID encoded.

# Related

- [Architecture overview](/architecture.md)
