---
type: Source File
title: frontend/src/components/FileUpload.jsx
description: Renders a project-file upload form and a table of registered files, with validation and upload status messages.
resource: frontend/src/components/FileUpload.jsx
tags:
- javascript
- ui-component
role: UI component
language: javascript
lines: 35
symbols: 2
source_sha256: 6e1db90f646245a7506ef99a573f3b439172b186dd8c49bb910f176503fe2c6f
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Renders a project-file upload form and a table of registered files, with validation and upload status messages.

# Functions and classes

### `FileUpload` — React component · line 4

```
export default function FileUpload({ projectId, files = [], onUploaded })
```

Accepts a projectId, an optional files array, and an optional onUploaded callback, and renders controls for uploading a template or source file plus the registered-files table.

### `handleSubmit` — function · line 11

```
const handleSubmit = async (event) =>
```

Handles form submission by validating the selected file and role, uploading it through api.uploadFile, updating status messages, and invoking onUploaded after a successful upload.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)

Libraries: `react`

# Related

- [Architecture overview](/architecture.md)
