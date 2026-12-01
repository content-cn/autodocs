"""Section 3.4: the same call, with a system instruction."""

from google import genai
from google.genai import types  # NEW: the SDK's request types

from config import API_KEY, MODEL_NAME

client = genai.Client(api_key=API_KEY)

# NEW: standing rules for the whole conversation.
SYSTEM = "Answer in at most ten words."

response = client.models.generate_content(
    model=MODEL_NAME,
    contents="In one sentence, what is a pull request?",
    # NEW: the system instruction travels in the config.
    config=types.GenerateContentConfig(system_instruction=SYSTEM),
)
print(response.text)

meta = response.usage_metadata
print("input tokens: ", meta.prompt_token_count)
print("output tokens:", meta.candidates_token_count)
print("thinking:     ", meta.thoughts_token_count)
