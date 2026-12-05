"""One call to a model on Amazon Bedrock, and what it costs.

`converse` is Bedrock's one API for chat models: send a message, get a message back, with the number of tokens that
went in and came out. Bedrock charges per token, so the cost follows from those two counts.
"""

import logging
from dataclasses import dataclass

log = logging.getLogger(__name__)

# The setting QUAKE_DESK_MODEL_ID overrides this. The "us." prefix makes it a cross-Region inference profile:
# Bedrock may answer from any US Region, and you pay the price of the Region you call from.
DEFAULT_MODEL_ID = "us.amazon.nova-2-lite-v1:0"

# On-demand prices in US dollars per million tokens, (input, output), for calls from us-east-2 (US East, Ohio).
# Source: the AWS Price List file for Amazon Bedrock in us-east-2, read on 2026-11-30:
# https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-2/index.json
# It lists USE2-Nova2.0Lite-input-tokens at $0.00033 and USE2-Nova2.0Lite-output-tokens at $0.00275 per 1K tokens.
PRICES_PER_MILLION = {
    "us.amazon.nova-2-lite-v1:0": (0.33, 2.75),
}


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int


def ask(client, model_id: str, prompt: str, max_tokens: int = 200) -> Reply:
    """Send one prompt to the model and return its reply with the token counts. One request, one response."""
    log.info("converse: one user message to %s, at most %d tokens back", model_id, max_tokens)
    response = client.converse(
        modelId=model_id,
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": max_tokens},
    )
    usage = response["usage"]
    log.info("converse: stop reason %s after %d ms; %d tokens in, %d tokens out",
             response["stopReason"], response["metrics"]["latencyMs"], usage["inputTokens"], usage["outputTokens"])
    text = response["output"]["message"]["content"][0]["text"]
    return Reply(text=text, input_tokens=usage["inputTokens"], output_tokens=usage["outputTokens"])


def cost(tokens: int, price_per_million: float) -> float:
    """Dollars for this many tokens: tokens × price per million tokens ÷ 1,000,000."""
    return tokens * price_per_million / 1_000_000
