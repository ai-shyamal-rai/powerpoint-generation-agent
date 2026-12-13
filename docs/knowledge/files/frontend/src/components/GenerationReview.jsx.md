---
type: Source File
title: frontend/src/components/GenerationReview.jsx
description: Reviews a project’s outline approval, generation runs, slide previews, and quality findings, and lets users start generation or regenerate selected slides.
resource: frontend/src/components/GenerationReview.jsx
tags:
- javascript
- ui-component
role: UI component
language: javascript
lines: 65
symbols: 5
source_sha256: 85bc0fe5323e2c9c43466d3e761d057f398a716a229b8cd86c7526904a3d1587
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Reviews a project’s outline approval, generation runs, slide previews, and quality findings, and lets users start generation or regenerate selected slides.

# Functions and classes

### `GenerationReview` — React component · line 5

```
export default function GenerationReview({ projectId })
```

Accepts a projectId, loads the project outline and generation runs, and renders generation controls, run details, slide previews, and quality findings.

### `handleSelectRun` — function · line 30

```
const handleSelectRun = async (event) =>
```

Accepts a run-selection event, updates the selected run ID, and fetches that run’s details for the project.

### `start` — function · line 37

```
const start = async () =>
```

Checks that the project outline is saved and approved, then starts generation and refreshes the workspace, reporting success or failure.

### `toggleSlide` — function · line 45

```
const toggleSlide = (event, slideId) =>
```

Accepts a checkbox event and stable slide ID, then adds that ID to or removes it from the selected slides.

### `regenerate` — function · line 46

```
const regenerate = async () =>
```

Requires a selected run and at least one selected slide, submits those slide IDs for regeneration, and refreshes the workspace with a status message.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)
- [frontend/src/components/ArtifactDownloads.jsx](/files/frontend/src/components/ArtifactDownloads.jsx.md)

Libraries: `react`

# Related

- [Architecture overview](/architecture.md)
