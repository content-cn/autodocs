"""S4 planted failure, the way it is shown live: the SDK is told to retry 400 (4 attempts).
Times the whole call and counts attempts with the SDK's own retry log."""

import logging
import time

from google import genai
from google.genai import errors, types

from autodocs_project.config import API_KEY, MODEL_NAME

attempts = []
logging.basicConfig(level=logging.WARNING)
retry_log = logging.getLogger("google_genai._api_client")
retry_log.setLevel(logging.INFO)
retry_log.addHandler(type("Count", (logging.Handler,), {
    "emit": lambda self, record: attempts.append(record.getMessage())})())

storm = types.HttpRetryOptions(attempts=4, http_status_codes=[400])  # the planted mistake
client = genai.Client(api_key=API_KEY,
                      http_options=types.HttpOptions(retry_options=storm))
bad_tool = types.Tool(function_declarations=[types.FunctionDeclaration(
    name="count lines", description="Count lines.",
    parameters_json_schema={"type": "object", "properties": {}})])
start = time.monotonic()
try:
    client.models.generate_content(model=MODEL_NAME, contents="Say hi.",
                                   config=types.GenerateContentConfig(tools=[bad_tool]))
except errors.APIError as exc:
    print(f"after {time.monotonic() - start:.1f} s: {exc.code} {exc.status} · "
          f"{str(exc.message)[:90]}")
print(f"retries logged by the SDK: {len(attempts)}")
for line in attempts:
    print("  ", line[:150])
