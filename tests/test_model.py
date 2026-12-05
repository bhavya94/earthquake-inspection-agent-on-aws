import boto3
import pytest
from botocore.stub import Stubber

from quake_desk.model import ask, cost

PROMPT = "What does the magnitude of an earthquake measure? Answer in one sentence."


def test_one_call_returns_the_reply_its_token_counts_and_their_cost():
    # Fake keys: the Stubber answers before any request leaves the process, so the test never reaches AWS.
    client = boto3.client("bedrock-runtime", region_name="us-east-2",
                          aws_access_key_id="testing", aws_secret_access_key="testing")
    stubber = Stubber(client)
    stubber.add_response(
        "converse",
        {"output": {"message": {"role": "assistant", "content": [{"text": "The energy that the earthquake released."}]}},
         "stopReason": "end_turn",
         "usage": {"inputTokens": 14, "outputTokens": 71, "totalTokens": 85},
         "metrics": {"latencyMs": 412}},
        expected_params={"modelId": "us.amazon.nova-2-lite-v1:0",
                         "messages": [{"role": "user", "content": [{"text": PROMPT}]}],
                         "inferenceConfig": {"maxTokens": 200}},
    )
    with stubber:
        reply = ask(client, "us.amazon.nova-2-lite-v1:0", PROMPT)
    assert reply.text == "The energy that the earthquake released."
    assert (reply.input_tokens, reply.output_tokens) == (14, 71)
    assert cost(14, 0.33) == pytest.approx(0.00000462)  # 14 × $0.33 per million tokens
    assert cost(71, 2.75) == pytest.approx(0.00019525)  # 71 × $2.75 per million tokens
    assert cost(14, 0.33) + cost(71, 2.75) == pytest.approx(0.00019987)
