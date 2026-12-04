"""The agent loop, written by hand: think, act, look at the result, repeat. No tools yet."""

# Section 3.3, the finished agent.py. CHANGED: one line
# in honest_ticket_check: an answer that says there is no ticket
# is done.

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
    ModelClient,
    Usage,
    cost_usd,
)

SYSTEM_PROMPT = """You help document a code branch. Each turn, reply with exactly one line
starting with ASK: (a question you need answered) or ANSWER: (your final answer)."""
NO_MORE_INFO = (
    "No more information is available. Answer with what you have."
)


def answer_given(text: str) -> bool:
    """Default done check: any ANSWER counts."""
    return True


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
    is_done: Callable[[str], bool] = answer_given,
    max_steps: int = 8,
    log: Callable[[str], None] = print,
):
    """Loop until an ANSWER passes is_done or the step cap; return (answer, reason, usage)."""
    # Stop condition, written before the code: stop when an
    # ANSWER passes is_done (done), or after max_steps (cap).
    # Nothing else ends the run.
    # Start: the history holds only the goal.
    messages = [{"role": "user", "text": goal}]
    total = Usage()  # NEW: tokens for the whole run

    for step in range(1, max_steps + 1):
        # Ask the model; record its reply.
        reply = client.reply(SYSTEM_PROMPT, messages)
        total.add(reply.usage)  # NEW
        messages.append({"role": "model", "text": reply.text})

        # Show the step.
        # NEW: decide on the first line only; a reply may
        # have more.
        first_line = (
            reply.text.strip().splitlines()[0]
            if reply.text.strip()
            else ""
        )
        # CHANGED: the trace line now shows input tokens
        # and the cost so far, then the start of the
        # reply.
        log(
            f"step {step:2d} · {reply.usage.input_tokens:>6,} in · "
            f"${cost_usd(client.model, total):.5f} so far · {first_line[:70]}"
        )

        # Done? Then stop.
        if first_line.startswith("ANSWER:") and is_done(reply.text):
            return reply.text, f"done at step {step}", total

        # Not done: reply to it, and go round again.
        if first_line.startswith("ANSWER:"):
            observation = "Not done: the answer does not meet the goal. Try again."
        else:
            observation = NO_MORE_INFO
        messages.append({"role": "user", "text": observation})

    # Out of steps: the cap.
    return None, f"step cap of {max_steps} reached", total


# NEW: the command line: python agent.py "goal" --attach file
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
        f"counting call: {client.count_tokens([{'role': 'user', 'text': goal}]):,} tokens "
        "(messages only; the system prompt is not counted)"
    )

    # Run, then report.
    answer, reason, total = run_loop(
        client, goal, max_steps=args.max_steps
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
