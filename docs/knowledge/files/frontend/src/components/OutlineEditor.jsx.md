---
type: Source File
title: frontend/src/components/OutlineEditor.jsx
description: Renders a project outline editor for adding, editing, ordering, saving, approving, and assigning layouts to presentation slides.
resource: frontend/src/components/OutlineEditor.jsx
tags:
- javascript
- ui-component
role: UI component
language: javascript
lines: 72
symbols: 10
source_sha256: 1d56c7942bdbcbcf7c79b860613c8843f6623f5f6a7125948ae256e1491410d4
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Renders a project outline editor for adding, editing, ordering, saving, approving, and assigning layouts to presentation slides.

# Functions and classes

### `newSlide` — function · line 4

```
function newSlide(position)
```

Accepts a slide position and returns a new empty slide object with a generated stable ID and default outline fields.

### `OutlineEditor` — React component · line 8

```
export default function OutlineEditor({ projectId })
```

Accepts a projectId, loads that project's outline and template layouts, and renders controls for editing and managing its slides.

### `updateSlide` — function · line 30

```
const updateSlide = (slideId, field, value) =>
```

Accepts a slide ID, field name, and value and updates that field on the matching slide in component state.

### `handleSlideField` — function · line 31

```
const handleSlideField = (event, slideId) =>
```

Accepts a form event and slide ID and passes the input's name and value to updateSlide.

### `addSlide` — function · line 32

```
const addSlide = () =>
```

Adds a new blank slide to the current outline with a position after the existing slides.

### `removeSlide` — function · line 33

```
const removeSlide = (slideId) =>
```

Accepts a slide ID, removes the matching slide, and renumbers the remaining slides.

### `moveSlide` — function · line 34

```
const moveSlide = (index, direction) =>
```

Accepts a slide index and direction, swaps it with the adjacent slide when that position is valid, and renumbers the slides.

### `save` — function · line 41

```
const save = async () =>
```

Normalizes and validates slide fields, saves the outline through the API, and updates the displayed outline or error message.

### `approve` — function · line 50

```
const approve = async () =>
```

Requires a saved outline with at least one slide, requests approval through the API, and updates the outline or displays an error.

### `saveLayout` — function · line 58

```
const saveLayout = async (slide, layoutId) =>
```

Accepts a slide and layout ID, saves that slide's layout override through the API, then reloads the outline and template layouts.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)

Libraries: `react`

# Related

- [Architecture overview](/architecture.md)
