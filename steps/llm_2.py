"""Section 3.2: the same call, with the key and model from config.py."""

from google import genai

# CHANGED: the key and the model name come from config.py now.
from config import API_KEY, MODEL_NAME

client = genai.Client(api_key=API_KEY)
response = client.models.generate_content(
    model=MODEL_NAME,
    contents="In one sentence, what is a pull request?",
)
print(response.text)
