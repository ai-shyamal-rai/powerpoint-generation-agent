import json
import logging
from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.secretsmanager import get_secret

logger = logging.getLogger(__name__)


class BedrockClient:
    """Synchronous Bedrock runtime client for LLM calls."""

    def __init__(self) -> None:
        self._client = None
        self._model_id = None
        self._region = None

    def _ensure_client(self) -> None:
        """Lazy initialization of Bedrock client."""
        if self._client is None:
            self._region = get_secret("AWS_REGION") or "ap-south-1"
            self._model_id = get_secret("BEDROCK_MODEL_ID")
            if not self._model_id:
                raise RuntimeError("BEDROCK_MODEL_ID not configured in secrets")
            self._client = boto3.client(
                "bedrock-runtime",
                region_name=self._region,
                config=Config(
                    retries={"max_attempts": 3, "mode": "adaptive"},
                    read_timeout=60,
                    connect_timeout=10,
                ),
            )

    def invoke_model(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        top_p: float = 0.9,
        stop_sequences: list[str] | None = None,
    ) -> dict[str, Any]:
        """
        Invoke Bedrock model with the given prompt.

        Returns parsed response with generated text and usage metadata.
        """
        self._ensure_client()

        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
            "messages": [{"role": "user", "content": [{"type": "text", "text": prompt}]}],
        }

        if stop_sequences:
            body["stop_sequences"] = stop_sequences

        try:
            response = self._client.invoke_model(
                modelId=self._model_id,
                body=json.dumps(body),
                contentType="application/json",
                accept="application/json",
            )
            response_body = json.loads(response["body"].read())

            content_blocks = response_body.get("content", [])
            generated_text = ""
            for block in content_blocks:
                if block.get("type") == "text":
                    generated_text = block.get("text", "")
                    break

            usage = response_body.get("usage", {})

            return {
                "generated_text": generated_text,
                "input_tokens": usage.get("input_tokens", 0),
                "output_tokens": usage.get("output_tokens", 0),
                "stop_reason": response_body.get("stop_reason"),
                "model_id": self._model_id,
            }

        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "Unknown")
            error_message = e.response.get("Error", {}).get("Message", str(e))
            logger.error(f"Bedrock ClientError: {error_code} - {error_message}")
            raise RuntimeError(f"Bedrock API error: {error_code}") from e
        except BotoCoreError as e:
            logger.error(f"Bedrock BotoCoreError: {e}")
            raise RuntimeError(f"Bedrock connection error: {e}") from e

    def invoke_model_with_schema(
        self,
        prompt: str,
        output_schema: dict[str, Any],
        max_tokens: int = 4096,
        temperature: float = 0.7,
    ) -> dict[str, Any]:
        """
        Invoke Bedrock model expecting JSON output matching the schema.

        Returns parsed JSON response.
        """
        schema_prompt = f"{prompt}\n\nRespond with valid JSON matching this schema:\n{json.dumps(output_schema, indent=2)}"

        result = self.invoke_model(
            prompt=schema_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
        )

        generated_text = result.get("generated_text", "").strip()

        # Try to extract JSON from response
        json_start = generated_text.find("{")
        json_end = generated_text.rfind("}") + 1

        if json_start >= 0 and json_end > json_start:
            json_str = generated_text[json_start:json_end]
            try:
                return json.loads(json_str)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON response: {e}")
                raise ValueError(f"Invalid JSON response: {generated_text}") from e

        raise ValueError(f"No JSON found in response: {generated_text}")


# Module-level singleton
_bedrock_client: BedrockClient | None = None


def get_bedrock_client() -> BedrockClient:
    """Get or create the Bedrock client singleton."""
    global _bedrock_client
    if _bedrock_client is None:
        _bedrock_client = BedrockClient()
    return _bedrock_client


def generate_text(
    prompt: str,
    max_tokens: int = 4096,
    temperature: float = 0.7,
    system_prompt: str | None = None,
) -> dict[str, Any]:
    """Generate text and return the response shape expected by workflows."""
    full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
    result = get_bedrock_client().invoke_model(
        prompt=full_prompt,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return {
        "content": result.get("generated_text", ""),
        "usage": {
            "input_tokens": result.get("input_tokens", 0),
            "output_tokens": result.get("output_tokens", 0),
        },
        "model_id": result.get("model_id"),
    }
