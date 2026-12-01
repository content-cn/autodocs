"""Section 5.5: a trace line per step, and the running cost."""

from collections.abc import Callable

# CHANGED: also import Usage and cost_usd, for the running total.
from llm import ModelClient, Usage, cost_usd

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


if __name__ == "__main__":
    from scripted import ScriptedClient

    client = ScriptedClient(["ASK: Is there a ticket?"])
    answer, reason, total = run_loop(
        client, "Cite the ticket.", max_steps=4
    )
    print(reason, "·", total)
