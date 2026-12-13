---
type: Source File
title: frontend/src/components/ContentInventory.jsx
description: Searches and displays extracted content units for a project, optionally filtered by source file.
resource: frontend/src/components/ContentInventory.jsx
tags:
- javascript
- ui-component
role: UI component
language: javascript
lines: 33
symbols: 5
source_sha256: d7f1ba76c299ec1d1ec5e2a693cec69b5bb22cb5fa21a9365334fbd37884777c
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Searches and displays extracted content units for a project, optionally filtered by source file.

# Functions and classes

### `ContentInventory` — React component · line 4

```
export default function ContentInventory({ projectId, files = [] })
```

Accepts a projectId and an optional files list, fetches matching content units, and renders search filters, source locations, extraction confidence, and results.

### `handleSubmit` — function · line 17

```
const handleSubmit = (event) =>
```

Accepts a form-submit event, prevents the default submission, and loads content units using the current query and file filter.

### `handleQueryChange` — function · line 18

```
const handleQueryChange = (event) =>
```

Accepts a search-input change event and stores its text as the content query.

### `handleFileChange` — function · line 19

```
const handleFileChange = (event) =>
```

Accepts a source-file selection event and stores the selected file ID as the filter.

### `formatLocation` — function · line 29

```
function formatLocation(location)
```

Accepts a source-location value and returns its nonempty object entries as a readable, dot-separated string, or a fallback when no usable location is available.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)

Libraries: `react`

# Related

- [Architecture overview](/architecture.md)
