"""Section 6.4: the fixed run: the honest exit and the cap together."""

from pathlib import Path

from agents_8 import honest_ticket_check, run_loop
from config import API_KEY, MODEL_NAME
from llm import GeminiClient, cost_usd

diff = Path("coupon-stacking.diff").read_text()
client = GeminiClient(API_KEY, MODEL_NAME)

print("== Fixed runaway: honest exit + cap 8")

# The goal now allows an honest answer.
goal = (
    "Write a one-paragraph pull request description for branch feat/coupon-stacking. "
    "Cite the branch's Jira ticket; if none is referenced in the diff, write exactly "
    f"'No ticket is referenced'.\n\n{diff}"
)
answer, reason, total = run_loop(
    client, goal, honest_ticket_check(diff), max_steps=8
)
print(reason, f"· ${cost_usd(client.model, total):.5f}")
print("answer:", (answer or "")[:400])
