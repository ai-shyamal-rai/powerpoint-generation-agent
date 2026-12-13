---
type: Source File
title: frontend/src/components/ProjectForm.jsx
description: Collects a project brief and presentation preferences and submits them to create a project.
resource: frontend/src/components/ProjectForm.jsx
tags:
- javascript
- ui-component
role: UI component
language: javascript
lines: 76
symbols: 3
source_sha256: 63539be1073b3a608439e4486084df0fec165d04e333a5aa55f6fc9c0a565acc
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Collects a project brief and presentation preferences and submits them to create a project.

# Functions and classes

### `ProjectForm` — React component · line 6

```
export default function ProjectForm({ onCreated, onCancel })
```

Accepts onCreated and optional onCancel callbacks, renders the project setup form, validates its inputs, and creates a project through the API.

### `handleChange` — function · line 12

```
const handleChange = (e) =>
```

Accepts a form-field change event and stores the field’s value or checkbox state in the project form data.

### `handleSubmit` — function · line 20

```
const handleSubmit = async (event) =>
```

Accepts a form-submit event, validates the project name and slide-count range, builds project settings, creates the project through the API, and calls onCreated with the result.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)

Libraries: `react`

# Related

- [Architecture overview](/architecture.md)
