"""Section 3.3: the same call, and what it cost in tokens."""

from google import genai

from config import API_KEY, MODEL_NAME

client = genai.Client(api_key=API_KEY)
response = client.models.generate_content(
    model=MODEL_NAME,
    contents="In one sentence, what is a pull request?",
)
print(response.text)

# NEW: every response reports how many tokens it read and wrote.
meta = response.usage_metadata
print("input tokens: ", meta.prompt_token_count)
print("output tokens:", meta.candidates_token_count)
# NEW: tokens spent thinking are billed as output too (None if
# none).
print("thinking:     ", meta.thoughts_token_count)
