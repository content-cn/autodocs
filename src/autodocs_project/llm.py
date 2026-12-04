"""The model interface: every model call goes through ModelClient, so providers can be swapped."""

from dataclasses import dataclass, field
from typing import Any, Protocol

from google import genai
from google.genai import types
from pydantic import BaseModel  # NEW

# CHANGED: the key, the model and the prices come from config.py.
from config import API_KEY, MODEL_NAME, PRICES_USD_PER_MILLION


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


# NEW: one call the model asks for. id ties a result to its call.
@dataclass
class ToolCall:
    """One tool the model asked us to run."""

    id: str | None
    name: str
    args: dict[str, Any]


# NEW: one entry in the conversation. Before this, a message was a
# dictionary with a role and some text.
@dataclass
class Message:
    """One entry in the conversation: the agent's whole memory is a list of these."""

    role: str  # "user", "model" or "tool"
    text: str = ""
    # field(default_factory=list) gives every new Message its
    # own empty list, instead of one list shared by all of them.
    tool_calls: list[ToolCall] = field(default_factory=list)
    # [{"id", "name", "result"}]
    tool_results: list[dict] = field(default_factory=list)
    # The provider's own copy of a model turn, sent back unchanged.
    raw: Any = None


# CHANGED: a reply now carries tool calls and its own message.
@dataclass
class ModelReply:
    """What came back from one model call."""

    text: str
    tool_calls: list[ToolCall]
    usage: Usage
    message: Message


# NEW: the door. A Protocol describes a shape: any class with a
# model attribute and these two methods counts as a ModelClient,
# without inheriting from it. The loop will accept any of them:
# GeminiClient, another provider, or a fake one in a test.
class ModelClient(Protocol):
    """Anything that can answer a conversation. The agent loop only talks to this."""

    model: str

    # CHANGED: the history is Messages, and the tools on offer go in.
    def reply(
        self,
        system: str,
        history: list[Message],
        tools: list,
        output_schema: type[BaseModel] | None = None,  # NEW
    ) -> ModelReply:
        """Send the conversation and tools; with output_schema, the answer must fit it."""
        ...

    def count_tokens(self, history: list[Message]) -> int:
        """Ask the provider how many input tokens the conversation is."""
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

    # CHANGED: model turns and tool results go back too.
    def to_contents(self, history: list[Message]) -> list[types.Content]:
        """Convert our messages into Gemini Content objects."""
        contents = []
        for message in history:
            if message.role == "model":
                # The raw turn keeps Gemini's thought signatures,
                # which it requires back.
                contents.append(message.raw)
            elif message.role == "tool":
                # Every result for one model turn goes back
                # together, in one message. The id ties each
                # result to the call that asked for it.
                parts = [
                    types.Part(
                        function_response=types.FunctionResponse(
                            id=r["id"], name=r["name"], response=r["result"]
                        )
                    )
                    for r in message.tool_results
                ]
                contents.append(types.Content(role="user", parts=parts))
            else:
                contents.append(
                    types.Content(
                        role="user", parts=[types.Part(text=message.text)]
                    )
                )
        return contents

    # NEW: describe our tools in Gemini's format: a name, a
    # description and a JSON schema for each.
    def to_tools(self, tools: list) -> list[types.Tool]:
        """Describe our tools to Gemini: name, description and JSON schema."""
        if not tools:
            return []
        declarations = [
            types.FunctionDeclaration(
                name=tool.name,
                description=tool.description,
                parameters_json_schema=tool.args_model.model_json_schema(),
            )
            for tool in tools
        ]
        return [types.Tool(function_declarations=declarations)]

    # CHANGED: send the tools; read back the calls.
    def reply(
        self,
        system: str,
        history: list[Message],
        tools: list,
        output_schema: type[BaseModel] | None = None,  # NEW
    ) -> ModelReply:
        """Send the conversation and tools to Gemini and return its next turn."""
        config = types.GenerateContentConfig(
            system_instruction=system,
            tools=self.to_tools(tools),
            # The SDK can run Python functions for us. We switch
            # that off: the loop that runs tools is exactly what
            # we are writing.
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
        )
        # NEW: ask for JSON in the shape of the pydantic class.
        if output_schema is not None:
            config.response_mime_type = "application/json"
            config.response_schema = output_schema
        response = self.client.models.generate_content(
            model=self.model,
            contents=self.to_contents(history),
            config=config,
        )

        # A model turn is a list of parts: text, or function calls.
        content = response.candidates[0].content
        calls = [
            ToolCall(
                id=part.function_call.id,
                name=part.function_call.name,
                args=dict(part.function_call.args or {}),
            )
            for part in content.parts or []
            if part.function_call
        ]
        text = "".join(
            part.text
            for part in content.parts or []
            if part.text and not part.thought
        )

        # Read the token counts.
        meta = response.usage_metadata
        usage = Usage(
            meta.prompt_token_count or 0,
            (meta.candidates_token_count or 0)
            + (meta.thoughts_token_count or 0),
        )
        message = Message(
            role="model", text=text, tool_calls=calls, raw=content
        )
        return ModelReply(text, calls, usage, message)

    # Ask the provider to count tokens before sending. It
    # counts only the messages, not the system instruction.
    def count_tokens(self, history: list[Message]) -> int:
        """Ask Gemini how many input tokens the messages are (the system prompt isn't counted)."""
        return self.client.models.count_tokens(
            model=self.model, contents=self.to_contents(history)
        ).total_tokens


if __name__ == "__main__":
    # NEW: one call with an output shape and no tools.
    from writeup import FunctionNote

    code = (
        "def total(prices: list[float]) -> float:\n"
        "    return round(sum(prices), 2)\n"
    )
    client = GeminiClient(API_KEY, MODEL_NAME)
    reply = client.reply(
        "Describe the function you are shown.",
        [Message(role="user", text=f"path: shop/cart.py\n\n{code}")],
        [],
        FunctionNote,
    )
    print(reply.text)
    print(FunctionNote.model_validate_json(reply.text).function)
    print(reply.usage)
