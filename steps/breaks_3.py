"""Step 13: a lost result: one of the model's calls never gets its answer back."""

from agents_3 import run_loop
from config import API_KEY, MODEL_NAME
from llm_2 import GeminiClient, cost_usd
from practice_tools_2 import count_lines, list_directory
from tools_3 import Tool


# The planted mistake, in this demo only: of each batch of
# results, only the first is sent back.
class DroppingClient(GeminiClient):
    """A client that loses all but the first result of every batch."""

    def to_contents(self, history):
        """Build the contents as usual, then cut each batch of results to one."""
        contents = super().to_contents(history)
        for content in contents:
            if (
                content.role == "user"
                and content.parts
                and content.parts[0].function_response
            ):
                content.parts = content.parts[:1]
        return contents


goal = "How many lines do app/main.py and app/utils.py each have?"
tools = [Tool.from_function(count_lines), Tool.from_function(list_directory)]

for label, client in [
    ("both results sent back", GeminiClient(API_KEY, MODEL_NAME)),
    ("one result lost", DroppingClient(API_KEY, MODEL_NAME)),
]:
    print(f"== {label}")
    answer, reason, total = run_loop(client, goal, tools, max_steps=8)
    print(
        f"\n{reason} · {total.input_tokens:,} in / {total.output_tokens:,} out · "
        f"${cost_usd(client.model, total):.5f}"
    )
    print(answer, "\n")
