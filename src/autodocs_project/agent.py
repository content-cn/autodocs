"""The agent loop, written by hand: think, act, run the tools, look at the results, repeat."""

# Section 3.4: the finished loop with tools: it runs every call
# and sends all the results back.

import argparse  # NEW: reads the command line
import re  # NEW: regular expressions, to find tickets
import sys  # NEW
from collections.abc import Callable
from pathlib import Path  # NEW: reads the attached file

# NEW: the key and the model, and the real client, for main().
from llm import (
    API_KEY,
    MODEL_NAME,
    GeminiClient,
    Message,  # NEW
    ModelClient,
    Usage,
    cost_usd,
)
from tools import Tool, run_tool  # CHANGED: run_tool

# CHANGED: the model no longer writes ASK: or ANSWER: lines. It
# answers by calling the tools it is given, or by replying.
SYSTEM_PROMPT = """You answer questions about files by calling the tools you are given.
Never guess what a tool could tell you. Ask for several tools at once when they do not
depend on each other. When you have everything you need, reply with your answer and no
tool call."""


# CHANGED: an answer is now any non-empty reply with no tool call.
def answer_given(text: str) -> bool:
    """Default done check: any non-empty answer counts."""
    return bool(text.strip())


# CHANGED: a log parameter (print by default; a test can silence
# it), and a third return value: the total usage of the run.
# NEW: builds a done check for one source text (here, the diff).
def honest_ticket_check(source: str) -> Callable[[str], bool]:
    """Done check with an honest exit: cited tickets must be in the source, or none claimed."""

    # The check itself: the loop calls it with each ANSWER.
    def is_done(text: str) -> bool:
        """True if it cites tickets, all in the source."""
        # Every JIRA-<digits> the answer mentions.
        cited = re.findall(r"\bJIRA-\d+\b", text)

        if cited:
            # An invented ticket isn't in the source, so it fails.
            return all(ticket in source for ticket in cited)

        # CHANGED (was: return False): the honest exit.
        # Saying there is no ticket now counts as done.
        return "No ticket is referenced" in text

    return is_done


def run_loop(
    client: ModelClient,
    goal: str,
    tools: list[Tool],  # NEW: the tools on offer
    is_done: Callable[[str], bool] = answer_given,
    max_steps: int = 8,
    log: Callable[[str], None] = print,
):
    """Loop until an answer passes is_done or the step cap; return (answer, reason, usage)."""
    # Stop condition, written before the code: stop when the
    # model replies with no tool call and the text passes
    # is_done (done), or after max_steps (cap).
    history = [Message(role="user", text=goal)]  # CHANGED
    # NEW: find a tool by the name the model gives.
    tools_by_name = {tool.name: tool for tool in tools}
    total = Usage()

    for step in range(1, max_steps + 1):
        # CHANGED: ask the model, offering the tools.
        reply = client.reply(SYSTEM_PROMPT, history, tools)
        total.add(reply.usage)
        history.append(reply.message)

        # CHANGED: show the calls it asked for, or its text.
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
    """Run one goal from the command line: python agent.py "goal" [--attach file]."""
    # Read the command line.
    parser = argparse.ArgumentParser(prog="agent.py")
    parser.add_argument("goal")
    parser.add_argument(
        "--attach", help="a file to append to the goal, e.g. a diff"
    )
    parser.add_argument("--max-steps", type=int, default=8)
    args = parser.parse_args(argv)

    # Build the goal and the client.
    goal = args.goal + (
        f"\n\n{Path(args.attach).read_text()}"
        if args.attach
        else ""
    )
    client = GeminiClient(API_KEY, MODEL_NAME)

    # The counting call, before the run, to compare with the bill.
    print(
        f"counting call: {client.count_tokens([Message(role='user', text=goal)]):,} tokens "
        "(messages only; the system prompt is not counted)"
    )

    # NEW: the tools on offer, each built from one typed function.
    from practice_tools import count_lines, list_directory

    tools = [
        Tool.from_function(count_lines),
        Tool.from_function(list_directory),
    ]

    # Run, then report.
    answer, reason, total = run_loop(
        client, goal, tools, max_steps=args.max_steps
    )
    print(
        f"\n{reason} · {total.input_tokens:,} in / {total.output_tokens:,} out · "
        f"${cost_usd(client.model, total):.5f}"
    )

    if answer:
        print(answer)

    # exit code 1 means no answer (the cap)
    return 0 if answer else 1


if __name__ == "__main__":
    sys.exit(main())
