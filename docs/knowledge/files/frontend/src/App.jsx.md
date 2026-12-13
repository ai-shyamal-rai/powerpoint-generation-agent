---
type: Source File
title: frontend/src/App.jsx
description: This file provides the application header and routes users to the project list or a project workspace.
resource: frontend/src/App.jsx
tags:
- javascript
- app-shell-and-routing
role: App shell and routing
language: javascript
lines: 31
symbols: 1
source_sha256: 8600173522a02986e2c1ebd11480bff1e857ca14ba92b926096638d15e0224e0
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

This file provides the application header and routes users to the project list or a project workspace.

- Screens (routes): `/`, `/projects/:projectId`, `*`

# Functions and classes

### `App` — React component · line 6

```
export default function App()
```

Renders the application shell with a home link, Projects navigation link, and routes for the project list, a workspace at `/projects/:projectId`, and a fallback to the project list.

# Dependencies

Project files this file uses:

- [frontend/src/pages/ProjectList.jsx](/files/frontend/src/pages/ProjectList.jsx.md)
- [frontend/src/pages/ProjectWorkspace.jsx](/files/frontend/src/pages/ProjectWorkspace.jsx.md)

Libraries: `react`, `react-router-dom`

# Related

- [Architecture overview](/architecture.md)
