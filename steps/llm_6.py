"""Section 3.6: put the call inside a class; the loop will only see the class."""

from dataclasses import dataclass

from google import genai
from google.genai import types

from config import API_KEY, MODEL_NAME


# NEW: a record for token counts. @dataclass writes __init__ for
# us.
@dataclass
class Usage:
    """Tokens used by one or more model calls."""

    input_tokens: int = 0
    output_tokens: int = 0


# NEW: what a call returns: the text, plus its usage.
@dataclass
class ModelReply:
    """The model's text and what the call cost in tokens."""

    text: str
    usage: Usage


# NEW: the class every other file will use instead of the SDK.
class GeminiClient:
    """ModelClient for Google's Gemini API (google-genai, generate_content)."""

    def __init__(self, api_key: str, model: str):
        """Create the SDK client for one model."""
        self.model = model
        self.client = genai.Client(api_key=api_key)

    def to_contents(
        self, messages: list[dict]
    ) -> list[types.Content]:
        """Turn {'role': 'user'|'model', 'text': ...} messages into Gemini Content objects."""
        # Our code uses plain dicts; only this method
        # knows Gemini's types. (Section 3.5 built the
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
        # MOVED here from section 3.5: the same call, now in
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

        # From section 3.3: thinking tokens are billed as output.
        output = (meta.candidates_token_count or 0) + (
            meta.thoughts_token_count or 0
        )

        # Hand back the text and its usage.
        return ModelReply(
            response.text or "",
            Usage(meta.prompt_token_count or 0, output),
        )


if __name__ == "__main__":
    # NEW: try it. The same conversation as section 3.5, as plain
    # dicts.
    client = GeminiClient(API_KEY, MODEL_NAME)
    answer = client.reply(
        "Answer in at most ten words.",
        [
            {"role": "user", "text": "What is a pull request?"},
            {
                "role": "model",
                "text": "A request to merge your branch's changes.",
            },
            {"role": "user", "text": "Who usually reviews it?"},
        ],
    )
    print(answer.text)
    print(answer.usage)
