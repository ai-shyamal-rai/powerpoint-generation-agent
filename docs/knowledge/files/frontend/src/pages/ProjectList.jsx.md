---
type: Source File
title: frontend/src/pages/ProjectList.jsx
description: This file renders the Projects screen, loading existing projects and allowing users to create and open projects.
resource: frontend/src/pages/ProjectList.jsx
tags:
- javascript
- page-screen
role: Page (screen)
language: javascript
lines: 51
symbols: 3
source_sha256: 7c6fc5b84c21807f783379f2ae0190fb0a4845b847382e5e3f2bc8e9e9db905d
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This file renders the Projects screen, loading existing projects and allowing users to create and open projects.

# Functions and classes

### `readableDate` — function · line 6

```
function readableDate(value)
```

Accepts a date value and returns its locale-formatted date and time, or an em dash for a missing or invalid value.

### `ProjectList` — React component · line 12

```
export default function ProjectList()
```

Renders the project list screen, loads projects through `api.listProjects`, and displays loading, error, empty, creation-form, or project-table states.

### `handleCreated` — function · line 33

```
const handleCreated = (project) =>
```

Accepts a newly created project, places it at the start of the project list while removing any prior entry with the same ID, and closes the creation form.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)
- [frontend/src/components/ProjectForm.jsx](/files/frontend/src/components/ProjectForm.jsx.md)

Libraries: `react`, `react-router-dom`

# Related

- [Architecture overview](/architecture.md)
