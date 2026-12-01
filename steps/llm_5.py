"""Section 3.5: a system instruction, and a conversation with roles."""

from google import genai
from google.genai import types

from config import API_KEY, MODEL_NAME

client = genai.Client(api_key=API_KEY)

SYSTEM = "Answer in at most ten words."

# CHANGED: contents was one string. Now it is the conversation so
# far, in order. Each message has a role: "user" (our side) or
# "model" (its earlier replies). The model remembers nothing
# between calls; it knows its last answer only because we send it.
messages = [
    types.Content(
        role="user",
        parts=[types.Part(text="What is a pull request?")],
    ),
    types.Content(
        role="model",
        parts=[
            types.Part(
                text="A request to merge your branch's changes."
            )
        ],
    ),
    types.Content(
        role="user",
        parts=[types.Part(text="Who usually reviews it?")],
    ),
]
response = client.models.generate_content(
    model=MODEL_NAME,
    contents=messages,
    config=types.GenerateContentConfig(system_instruction=SYSTEM),
)
print(response.text)

meta = response.usage_metadata
print("input tokens: ", meta.prompt_token_count)
print("output tokens:", meta.candidates_token_count)
print("thinking:     ", meta.thoughts_token_count)
