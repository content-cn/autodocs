"""S4 planted failure: retrying a 400. Sends one request that Gemini rejects (a tool whose name
has a space) four times, timing each attempt; then 12 more bad requests and one good one, to see
whether rejected requests count against the free tier's per-minute limit. Run from the project folder: uv run python steps/try5_retry_storm.py"""

import time

from google import genai
from google.genai import errors, types

from autodocs_project.config import API_KEY, MODEL_NAME

MODEL = MODEL_NAME
client = genai.Client(api_key=API_KEY)  # SDK default retry policy
bad_tool = types.Tool(function_declarations=[types.FunctionDeclaration(
    name="count lines", description="Count lines.",
    parameters_json_schema={"type": "object", "properties": {}})])
bad = types.GenerateContentConfig(tools=[bad_tool])


def attempt(label, config, text="Say hi."):
    """One call; print the status, the message and the time taken."""
    start = time.monotonic()
    try:
        response = client.models.generate_content(model=MODEL, contents=text, config=config)
        meta = response.usage_metadata
        print(f"{label}: OK in {time.monotonic() - start:.2f} s · "
              f"{meta.prompt_token_count} in / {meta.candidates_token_count} out")
    except errors.APIError as exc:
        print(f"{label}: {exc.code} {exc.status} in {time.monotonic() - start:.2f} s · "
              f"{str(exc.message)[:110]}")


print("--- the storm: the same bad request, retried 4 times")
for n in range(1, 5):
    attempt(f"attempt {n}", bad)
print("--- 12 more bad requests (16 in all), then one good request, all within a minute")
for n in range(5, 17):
    attempt(f"bad {n}", bad)
attempt("good", types.GenerateContentConfig(max_output_tokens=10))
