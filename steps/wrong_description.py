"""Section 5.3: a description that is not true, tried with the model."""

from dataclasses import replace

from agent import run_loop
from llm import API_KEY, MODEL_NAME, GeminiClient, cost_usd
from practice_tools import count_lines, list_directory, show_line
from tools import Tool

client = GeminiClient(API_KEY, MODEL_NAME)
goal = "What is the first line of app/utils.py?"

true_tool = Tool.from_function(show_line)

# The planted mistake: the description says line_number starts
# at 0, but the code still counts from 1.
wrong_tool = replace(
    true_tool,
    description=(
        "Return one line of a file under practice/. "
        "line_number starts at 0 (the first line)."
    ),
)

for label, show_line_tool in [("wrong", wrong_tool), ("true", true_tool)]:
    print(f"== {label} description")
    tools = [
        Tool.from_function(count_lines),
        Tool.from_function(list_directory),
        show_line_tool,
    ]
    answer, reason, total = run_loop(client, goal, tools, max_steps=8)
    print(
        f"\n{reason} · {total.input_tokens:,} in / {total.output_tokens:,} out · "
        f"${cost_usd(client.model, total):.5f}"
    )
    print(answer, "\n")
