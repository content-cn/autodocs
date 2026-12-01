"""Section 5.1: one step of an agent: send the goal, read one reply."""

import sys
from pathlib import Path

from config import API_KEY, MODEL_NAME
from llm import GeminiClient

# The rules the model gets on every call: one line, ASK: or
# ANSWER:.
SYSTEM_PROMPT = """You help document a code branch. Each turn, reply with exactly one line
starting with ASK: (a question you need answered) or ANSWER: (your final answer)."""

client = GeminiClient(API_KEY, MODEL_NAME)

# The goal, with the attached file (the diff) added at the end.
goal = sys.argv[1] + "\n\n" + Path(sys.argv[2]).read_text()

# The message list: everything the model will know. One message so
# far.
messages = [{"role": "user", "text": goal}]
reply = client.reply(SYSTEM_PROMPT, messages)
print(reply.text)
print(reply.usage)
