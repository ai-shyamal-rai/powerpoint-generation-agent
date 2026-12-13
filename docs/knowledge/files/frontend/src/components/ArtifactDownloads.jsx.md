---
type: Source File
title: frontend/src/components/ArtifactDownloads.jsx
description: Lists a generation run’s output artifacts and provides downloads for artifacts marked ready.
resource: frontend/src/components/ArtifactDownloads.jsx
tags:
- javascript
- ui-component
role: UI component
language: javascript
lines: 23
symbols: 2
source_sha256: 20002a9f3cd0221919865e124204a62d5aea706633c7a8cf6bbd15358511d72c
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Lists a generation run’s output artifacts and provides downloads for artifacts marked ready.

# Functions and classes

### `ArtifactDownloads` — React component · line 4

```
export default function ArtifactDownloads({ projectId, artifacts = [] })
```

Accepts a projectId and optional artifacts list, renders artifact details and download controls, and displays download errors.

### `download` — function · line 7

```
const download = async (artifact) =>
```

Accepts an artifact, fetches its file through the project artifact API, triggers a browser download using its filename, and reports errors.

# Dependencies

Project files this file uses:

- [frontend/src/services/api.js](/files/frontend/src/services/api.js.md)

Libraries: `react`

# Related

- [Architecture overview](/architecture.md)
