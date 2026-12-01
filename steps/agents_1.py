"""Step 1: the loop from last session, asked something only the repository knows."""

# Nothing new is built here. This is the finished loop from last session
# (agent.py) with a question it has no way to answer.

from agent import run_loop
from config import API_KEY, MODEL_NAME
from llm import GeminiClient, cost_usd

client = GeminiClient(API_KEY, MODEL_NAME)

# The loop is not given the diff. The answer is in the repository,
# and the loop has no way to look.
goal = (
    "What did the branch feat/coupon-stacking change? "
    "Name the files and functions."
)
answer, reason, total = run_loop(client, goal, max_steps=8)
print(
    f"\n{reason} · {total.input_tokens:,} in / "
    f"{total.output_tokens:,} out · ${cost_usd(client.model, total):.5f}"
)
print(answer)
