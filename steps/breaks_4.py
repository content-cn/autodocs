"""Step 14: a tool that answers -1 for a missing file: rule 6, name the failure honestly."""

from agents_3 import run_loop
from config import API_KEY, MODEL_NAME
from llm_2 import GeminiClient, cost_usd
from practice_tools_2 import count_lines, list_directory
from tools_3 import Tool

client = GeminiClient(API_KEY, MODEL_NAME)
tools = [Tool.from_function(count_lines), Tool.from_function(list_directory)]

# app/helpers.py does not exist: count_lines answers -1, and the
# model has to work out what -1 means from the docstring and its
# other tool.
goal = "How many lines do app/main.py and app/helpers.py each have?"
answer, reason, total = run_loop(client, goal, tools, max_steps=8)
print(
    f"\n{reason} · {total.input_tokens:,} in / {total.output_tokens:,} out · "
    f"${cost_usd(client.model, total):.5f}"
)
print(answer)
