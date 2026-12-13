---
type: Source File
title: backend/app/services/bedrock_client.py
description: Provides a lazily initialized AWS Bedrock Runtime client and helpers for generating text and parsing schema-shaped JSON responses.
resource: backend/app/services/bedrock_client.py
tags:
- python
- business-logic-service
role: Business logic (service)
language: python
lines: 170
symbols: 7
source_sha256: b97ee94d13a9d822d2482ef27b39a064f166bbbb3023b5d9d03996f47dc8a226
generated:
  by: agentic-sdlc/knowledge-1+llm
  at: '2026-12-13T14:03:24Z'
status: stable
---

# Purpose

Provides a lazily initialized AWS Bedrock Runtime client and helpers for generating text and parsing schema-shaped JSON responses.

# Functions and classes

### `BedrockClient` — class · line 14

```
class BedrockClient
```

Defines the synchronous client used to invoke the configured Bedrock model.

#### `BedrockClient.__init__` — method · line 17

```
def __init__(self) -> None
```

Initializes the client, model ID, and region fields to None without creating an AWS client yet.

#### `BedrockClient._ensure_client` — method · line 22

```
def _ensure_client(self) -> None
```

Loads AWS_REGION and BEDROCK_MODEL_ID from secrets and lazily creates a configured bedrock-runtime client, raising an error if the model ID is missing.

#### `BedrockClient.invoke_model` — method · line 39

```
def invoke_model(self, prompt: str, max_tokens: int=4096, temperature: float=0.7, top_p: float=0.9, stop_sequences: list[str] | None=None) -> dict[str, Any]
```

Accepts a prompt and generation settings, invokes the configured Bedrock model, and returns generated text, token usage, stop reason, and model ID.

#### `BedrockClient.invoke_model_with_schema` — method · line 100

```
def invoke_model_with_schema(self, prompt: str, output_schema: dict[str, Any], max_tokens: int=4096, temperature: float=0.7) -> dict[str, Any]
```

Accepts a prompt, JSON schema, and generation settings, asks Bedrock for matching JSON, and returns the parsed JSON object or raises ValueError if no valid JSON is found.

### `get_bedrock_client` — function · line 141

```
def get_bedrock_client() -> BedrockClient
```

Returns the module-level BedrockClient singleton, creating it on the first call.

### `generate_text` — function · line 149

```
def generate_text(prompt: str, max_tokens: int=4096, temperature: float=0.7, system_prompt: str | None=None) -> dict[str, Any]
```

Accepts a prompt, optional system prompt, and generation settings, then returns the generated content, input/output token usage, and model ID in the workflow response shape.

# Dependencies

Project files this file uses:

- [backend/app/secretsmanager.py](/files/backend/app/secretsmanager.py.md)

Libraries: `json`, `logging`, `typing`, `boto3`, `botocore.config`, `botocore.exceptions`

# Related

- [Architecture overview](/architecture.md)
