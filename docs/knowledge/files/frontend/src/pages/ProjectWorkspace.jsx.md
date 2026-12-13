---
type: Source File
title: frontend/src/pages/ProjectWorkspace.jsx
description: This file renders a selected project's workspace, overview, workflow sections, and deletion controls.
resource: frontend/src/pages/ProjectWorkspace.jsx
tags:
- javascript
- page-screen
role: Page (screen)
language: javascript
lines: 63
symbols: 2
source_sha256: 082a9990622045376bb4adb57e674ea8bb5f3847720638222212cc2d2f047b02
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This file renders a selected project's workspace, overview, workflow sections, and deletion controls.

# Functions and classes

### `ProjectWorkspace` — React component · line 13

```
export default function ProjectWorkspace()
```

Reads the project ID from the route, loads project details, and renders the project overview or the Files, Template, Content, Conflicts, Outline, and Generation workflow sections.

### `handleDelete` — function · line 32

```
const handleDelete = async () =>
```

Takes no arguments; asks for deletion confirmation, calls `api.deleteProject` if confirmed, displays the result or error message, and reloads project details after a successful request.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)
- [frontend/src/components/FileUpload.jsx](/files/frontend/src/components/FileUpload.jsx.md)
- [frontend/src/components/TemplateReview.jsx](/files/frontend/src/components/TemplateReview.jsx.md)
- [frontend/src/components/ContentInventory.jsx](/files/frontend/src/components/ContentInventory.jsx.md)
- [frontend/src/components/ConflictReview.jsx](/files/frontend/src/components/ConflictReview.jsx.md)
- [frontend/src/components/OutlineEditor.jsx](/files/frontend/src/components/OutlineEditor.jsx.md)
- [frontend/src/components/GenerationReview.jsx](/files/frontend/src/components/GenerationReview.jsx.md)

Libraries: `react`, `react-router-dom`

# Related

- [Architecture overview](/architecture.md)
