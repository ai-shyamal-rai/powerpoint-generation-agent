---
type: Source File
title: frontend/src/services/http.js
description: This file provides a fetch-based HTTP client that builds API URLs, serializes request data, parses responses, and reports errors.
resource: frontend/src/services/http.js
tags:
- javascript
- api-client
role: API client
language: javascript
lines: 101
symbols: 5
source_sha256: e2375ca5cd03edbeabc9b26e35687495370858f2c3e96af2c6b500c60865c160
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This file provides a fetch-based HTTP client that builds API URLs, serializes request data, parses responses, and reports errors.

# Functions and classes

### `toQuery` — function · line 9

```
function toQuery(params)
```

Accepts an optional params object and returns a URL query string, omitting empty values and repeating keys for array values.

### `withBase` — function · line 21

```
function withBase(path)
```

Accepts a path and returns it unchanged if it is absolute or already starts with `/api`; otherwise it prefixes `/api`.

### `messageFrom` — function · line 29

```
function messageFrom(data, status)
```

Accepts response data and an HTTP status and returns a readable error message, including formatted validation details when present.

### `readBody` — function · line 46

```
async function readBody(response)
```

Accepts a fetch response and returns null for an empty or 204 response, parsed JSON when possible, or response text when it is not JSON.

### `request` — function · line 67

```
export async function request(path, options = {})
```

Accepts a path and optional method, query params, body, headers, and abort signal; sends the fetch request, returns its parsed response data, or throws an Error with status and response data on failure.

# Related

- [Architecture overview](/architecture.md)
