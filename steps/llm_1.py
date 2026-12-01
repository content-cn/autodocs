"""Section 3.1: the smallest model call there is."""

import os

from dotenv import load_dotenv
from google import genai

# Read the .env file into the environment, so the key is in
# os.environ.
load_dotenv()

# Create the SDK client. The key comes from the environment
# (.env).
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# One request: which model, and some text. One response comes
# back.
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="In one sentence, what is a pull request?",
)
print(response.text)
