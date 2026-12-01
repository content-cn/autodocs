"""The agent loop, written by hand: think, act, run the tools, look at the results, repeat."""

# The finished loop, now with tools. NEW and CHANGED lines are
# marked against the loop without tools.

import argparse
import re
import sys
from collections.abc import Callable
from pathlib import Path

from config import API_KEY, MODEL_NAME
from llm_2 import GeminiClient, Message, ModelClient, Usage, cost_usd
from tools_3 import Tool, run_tool  # CHANGED: run_tool

# The model no longer writes ASK: or ANSWER: lines. It
# answers by calling the tools it is given, or by replying.
SYSTEM_PROMPT = """You answer questions about files by calling the tools you are given.
Never guess what a tool could tell you. Ask for several tools at once when they do not
depend on each other. When you have everything you need, reply with your answer and no
tool call."""


# An answer is now any non-empty reply with no tool call.
def answer_given(text: str) -> bool:
    """Default done check: any non-empty answer counts."""
    return bool(text.strip())


def honest_ticket_check(source: str) -> Callable[[str], bool]:
    """Done check with an honest exit: cited tickets must be in the source, or none claimed."""

    def is_done(text: str) -> bool:
        """True if every cited ticket is in the source, or the answer says there is none."""
        cited = re.findall(r"\bJIRA-\d+\b", text)

        if cited:
            return all(ticket in source for ticket in cited)

        return "No ticket is referenced" in text

    return is_done


def run_loop(
    client: ModelClient,
    goal: str,
    tools: list[Tool],
    is_done: Callable[[str], bool] = answer_given,
    max_steps: int = 8,
    log: Callable[[str], None] = print,
):
    """Loop until an answer passes is_done or the step cap; return (answer, reason, usage)."""
    # Stop condition, written before the code: stop when the
    # model replies with no tool call and the text passes
    # is_done (done), or after max_steps (cap).
    history = [Message(role="user", text=goal)]
    # NEW: find a tool by the name the model gives.
    tools_by_name = {tool.name: tool for tool in tools}
    total = Usage()

    for step in range(1, max_steps + 1):
        # Ask the model, offering the tools; record its reply.
        reply = client.reply(SYSTEM_PROMPT, history, tools)
        total.add(reply.usage)
        history.append(reply.message)

        # Show the step: the calls it asked for, or its text.
        asked = ", ".join(f"{c.name}({c.args})" for c in reply.tool_calls)
        log(
            f"step {step:2d} · {reply.usage.input_tokens:>6,} in · "
            f"${cost_usd(client.model, total):.5f} so far · "
            f"{asked or reply.text.strip()[:70]}"
        )

        # CHANGED (was: stop): run every call, then send ALL the
        # results back together, in one message, each with its
        # call's id. Then go round again.
        if reply.tool_calls:
            results = [
                {
                    "id": c.id,
                    "name": c.name,
                    "result": run_tool(tools_by_name, c.name, c.args),
                }
                for c in reply.tool_calls
            ]
            history.append(Message(role="tool", tool_results=results))
            continue

        # Done? Then stop.
        if is_done(reply.text):
            return reply.text, f"done at step {step}", total

        # Not done: reply to it, and go round again.
        history.append(
            Message(
                role="user",
                text="Not done: the answer does not meet the goal. Try again.",
            )
        )

    # Out of steps: the cap.
    return None, f"step cap of {max_steps} reached", total


def main(argv: list[str] | None = None) -> int:
    """Ask a question about the practice/ folder: python <this file> "question"."""
    from practice_tools_1 import count_lines, list_directory

    parser = argparse.ArgumentParser(prog=Path(sys.argv[0]).name)
    parser.add_argument("goal")
    parser.add_argument(
        "--attach", help="a file to append to the goal, e.g. a diff"
    )
    parser.add_argument("--max-steps", type=int, default=8)
    args = parser.parse_args(argv)

    goal = args.goal + (
        f"\n\n{Path(args.attach).read_text()}" if args.attach else ""
    )
    client = GeminiClient(API_KEY, MODEL_NAME)

    # The counting call, before the run, to compare with the bill.
    print(
        f"counting call: {client.count_tokens([Message(role='user', text=goal)]):,} tokens "
        "(messages only; the system prompt is not counted)"
    )

    # The tools on offer, each built from one typed function.
    tools = [
        Tool.from_function(count_lines),
        Tool.from_function(list_directory),
    ]

    answer, reason, total = run_loop(
        client, goal, tools, max_steps=args.max_steps
    )
    print(
        f"\n{reason} · {total.input_tokens:,} in / {total.output_tokens:,} out · "
        f"${cost_usd(client.model, total):.5f}"
    )

    if answer:
        print(answer)

    return 0 if answer else 1


if __name__ == "__main__":
    sys.exit(main())
