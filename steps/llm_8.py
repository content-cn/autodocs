"""Section 3.8: the model door: a ModelClient interface and token counting."""

from dataclasses import dataclass
from typing import Protocol  # NEW

from google import genai
from google.genai import types

from config import API_KEY, MODEL_NAME, PRICES_USD_PER_MILLION


@dataclass
class Usage:
    """Tokens used by one or more model calls."""

    input_tokens: int = 0
    output_tokens: int = 0

    # Add the usage of another call to this total.
    def add(self, other: "Usage") -> None:
        """Add another call's tokens to this total."""
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens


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


# The price of a usage, at the model's published rates.
def cost_usd(model: str, usage: Usage) -> float:
    """Cost of the usage at the published rates."""
    price = PRICES_USD_PER_MILLION[model]
    return (
        usage.input_tokens * price["input"]
        + usage.output_tokens * price["output"]
    ) / 1e6


class GeminiClient:
    """ModelClient for Google's Gemini API (google-genai, generate_content)."""

    def __init__(self, api_key: str, model: str):
        """Create the SDK client for one model."""
        # Refuse a model whose price we don't know.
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
        response = self.client.models.generate_content(
            model=self.model,
            contents=self.to_contents(messages),
            config=types.GenerateContentConfig(
                system_instruction=system
            ),
        )

        # Read the token counts.
        meta = response.usage_metadata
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
    system = "Answer in at most ten words."
    messages = [{"role": "user", "text": "What is a pull request?"}]
    total = Usage()

    # NEW: count the input before sending. Free, and it shows
    # what the call will read.
    print("First call, counted:", client.count_tokens(messages))
    first = client.reply(system, messages)
    print("Gemini:", first.text)
    messages.append({"role": "model", "text": first.text})
    total.add(first.usage)

    messages.append(
        {"role": "user", "text": "Who usually reviews it?"}
    )
    print("\nSecond call, counted:", client.count_tokens(messages))
    second = client.reply(system, messages)
    print("Gemini:", second.text)
    messages.append({"role": "model", "text": second.text})
    total.add(second.usage)

    print("\nTotal usage:", total)
    print(f"Total cost: ${cost_usd(client.model, total):.6f}")
