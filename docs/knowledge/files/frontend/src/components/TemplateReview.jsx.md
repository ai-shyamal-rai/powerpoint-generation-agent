---
type: Source File
title: frontend/src/components/TemplateReview.jsx
description: Loads and displays a project’s template profile, including its layouts, detected patterns, theme metadata, and design constraints.
resource: frontend/src/components/TemplateReview.jsx
tags:
- javascript
- ui-component
role: UI component
language: javascript
lines: 50
symbols: 5
source_sha256: fd25388437d2b1b585ff59ce3bbdd06ba13bb9072b99212c007606a0626205bf
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Loads and displays a project’s template profile, including its layouts, detected patterns, theme metadata, and design constraints.

# Functions and classes

### `TemplateReview` — React component · line 4

```
export default function TemplateReview({ projectId })
```

Accepts a projectId, loads its template profile, and renders analysis controls, profile details, layouts, patterns, and design constraints.

### `handleAnalyse` — function · line 18

```
const handleAnalyse = async () =>
```

Starts template analysis for the project, displays the API message or an error, and reloads the template profile.

### `handleLabelChange` — function · line 23

```
const handleLabelChange = (event) =>
```

Accepts a pattern-label input event and stores the edited label by the input’s name.

### `saveLabel` — function · line 27

```
const saveLabel = async (pattern) =>
```

Accepts a detected pattern, validates its corrected label, saves it through the project pattern API, and reloads the profile.

### `KeyValueList` — React component · line 46

```
function KeyValueList({ value })
```

Accepts a metadata value and renders its object entries as a definition list, or a fallback when there are no entries.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)

Libraries: `react`

# Related

- [Architecture overview](/architecture.md)
