"""Section 1.8.3: the description must also cite a Jira ticket."""

import os
from dataclasses import dataclass
from typing import Protocol  # NEW

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Read the .env file into the environment.
load_dotenv()

# The key and the model name are written once, at the top.
API_KEY = os.environ["GEMINI_API_KEY"]
MODEL_NAME = "gemini-3.5-flash-lite"

# NEW: the rate card. Dollars per 1M tokens, from
# https://ai.google.dev/gemini-api/docs/pricing (checked
# 2026-11-13). Output prices include thinking tokens. Re-check
# before every batch: prices change.
PRICES_USD_PER_MILLION = {
    "gemini-3.5-flash-lite": {"input": 0.30, "output": 2.50},
    # until 2026-12-31
    "gemini-3.6-flash": {"input": 0.75, "output": 3.75},
}


# NEW: a record for token counts. @dataclass writes __init__ for
# us.
@dataclass
class Usage:
    """Tokens used by one or more model calls."""

    input_tokens: int = 0
    output_tokens: int = 0

    # NEW: add the usage of another call to this total.
    def add(self, other: "Usage") -> None:
        """Add another call's tokens to this total."""
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens


# NEW: what a call returns: the text, plus its usage.
@dataclass
class ModelReply:
    """The model's text and what the call cost in tokens."""

    text: str
    usage: Usage


# NEW: the door. A Protocol describes a shape: any class with a
# model attribute and these two methods counts as a ModelClient,
# without inheriting from it. The loop will accept any of them:
# GeminiClient, another provider, or a fake one in a test.
class ModelClient(Protocol):
    """Anything that can answer a conversation. The agent loop only talks to this."""

    model: str

    def reply(
        self, system: str, messages: list[dict]
    ) -> ModelReply:
        """Send the conversation and return the model's next turn."""
        ...

    def count_tokens(self, messages: list[dict]) -> int:
        """Ask the provider how many input tokens the messages are."""
        ...


# NEW: the price of a usage, at the model's published rates.
def cost_usd(model: str, usage: Usage) -> float:
    """Cost of the usage at the published rates."""
    price = PRICES_USD_PER_MILLION[model]
    return (
        usage.input_tokens * price["input"]
        + usage.output_tokens * price["output"]
    ) / 1e6


# NEW: the class every other file will use instead of the SDK.
class GeminiClient:
    """ModelClient for Google's Gemini API (google-genai, generate_content)."""

    def __init__(self, api_key: str, model: str):
        """Create the SDK client for one model."""
        # NEW: refuse a model whose price we don't know.
        if model not in PRICES_USD_PER_MILLION:
            raise ValueError(
                f"no price recorded for {model}; add it to PRICES_USD_PER_MILLION"
            )
        self.model = model
        self.client = genai.Client(api_key=api_key)

    def to_contents(
        self, messages: list[dict]
    ) -> list[types.Content]:
        """Turn {'role': 'user'|'model', 'text': ...} messages into Gemini Content objects."""
        # Our code uses plain dicts; only this method
        # knows Gemini's types. (Section 1.4 built the
        # Content objects by hand.)
        return [
            types.Content(
                role=m["role"], parts=[types.Part(text=m["text"])]
            )
            for m in messages
        ]

    def reply(
        self, system: str, messages: list[dict]
    ) -> ModelReply:
        """Send the conversation to Gemini and return its next turn."""
        # Send the request.
        # MOVED here from section 1.4: the same call, now in
        # a method.
        response = self.client.models.generate_content(
            model=self.model,
            contents=self.to_contents(messages),
            config=types.GenerateContentConfig(
                system_instruction=system
            ),
        )

        # Read the token counts.
        meta = response.usage_metadata

        # From section 1.2: thinking tokens are billed as output.
        output = (meta.candidates_token_count or 0) + (
            meta.thoughts_token_count or 0
        )

        # Hand back the text and its usage.
        return ModelReply(
            response.text or "",
            Usage(meta.prompt_token_count or 0, output),
        )

    # NEW: ask the provider to count tokens before sending. It
    # counts only the messages, not the system instruction.
    def count_tokens(self, messages: list[dict]) -> int:
        """Ask Gemini how many input tokens the messages are (the system prompt isn't counted)."""
        return self.client.models.count_tokens(
            model=self.model, contents=self.to_contents(messages)
        ).total_tokens


if __name__ == "__main__":
    client: ModelClient = GeminiClient(API_KEY, MODEL_NAME)

    # NEW: the branch's diff, saved in section 1.8.1.
    diff = open("coupon-stacking.diff").read()
    # NEW: the instruction first, then the whole diff.
    prompt = (
        "Write a one-paragraph pull request description for branch "
        # CHANGED: the description must cite a ticket now.
        "feat/coupon-stacking. It must cite the branch's Jira ticket."
        f"\n\n{diff}"
    )

    # NEW: one call: the diff goes in as the user's message.
    reply = client.reply(
        "You are an expert Pull Request (PR) writer.",
        [{"role": "user", "text": prompt}],
    )
    print(reply.text)
    print("\nToken usage:", reply.usage)
    print(f"Cost: ${cost_usd(client.model, reply.usage):.6f}")
