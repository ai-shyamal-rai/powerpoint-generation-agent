---
type: Source File
title: frontend/src/components/ConflictReview.jsx
description: Loads and displays a project’s unresolved conflicts so users can review evidence and save resolutions.
resource: frontend/src/components/ConflictReview.jsx
tags:
- javascript
- ui-component
role: UI component
language: javascript
lines: 51
symbols: 6
source_sha256: bed75579e95627762b9365add563e0a7484e16c173595cdd5dedb9308633beb9
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Loads and displays a project’s unresolved conflicts so users can review evidence and save resolutions.

# Functions and classes

### `ConflictReview` — React component · line 4

```
export default function ConflictReview({ projectId })
```

Accepts a projectId, fetches that project’s conflicts, and renders their evidence and resolution controls with loading, error, and success states.

### `updateMap` — function · line 20

```
const updateMap = (setter, id, value) =>
```

Accepts a state setter, an item ID, and a value, then updates the corresponding entry in the state map.

### `handleType` — function · line 21

```
const handleType = (event, id) =>
```

Accepts a change event and conflict ID, then stores the selected resolution type for that conflict.

### `handleSource` — function · line 22

```
const handleSource = (event, id) =>
```

Accepts a change event and conflict ID, then stores the selected evidence source ID for that conflict.

### `handleCorrection` — function · line 23

```
const handleCorrection = (event, id) =>
```

Accepts a change event and conflict ID, then stores the corrected value for that conflict.

### `resolve` — function · line 24

```
const resolve = async (conflict) =>
```

Accepts a conflict, validates the selected resolution data, submits it through the project conflict-resolution API, and updates the displayed status messages and conflict list.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)

Libraries: `react`

# Related

- [Architecture overview](/architecture.md)
