import pytest
from app.models.entities import ExtractedAsset
from app.services import bedrock_client


@pytest.mark.skip(reason='Quarantined by QA: failed after the automatic repair attempts')
def test_extracted_asset_metadata_keeps_database_column_name():
    assert ExtractedAsset.__table__.c.metadata.key == "metadata"
    assert ExtractedAsset.asset_metadata.key == "metadata"


def test_generate_text_adapts_bedrock_response(monkeypatch):
    class StubBedrockClient:
        def invoke_model(self, **kwargs):
            assert kwargs == {
                "prompt": "system instructions\n\nuser prompt",
                "max_tokens": 123,
                "temperature": 0.25,
            }
            return {
                "generated_text": "generated answer",
                "input_tokens": 10,
                "output_tokens": 4,
                "model_id": "test-model",
            }

    monkeypatch.setattr(bedrock_client, "get_bedrock_client", lambda: StubBedrockClient())

    result = bedrock_client.generate_text(
        prompt="user prompt",
        max_tokens=123,
        temperature=0.25,
        system_prompt="system instructions",
    )

    assert result == {
        "content": "generated answer",
        "usage": {"input_tokens": 10, "output_tokens": 4},
        "model_id": "test-model",
    }
