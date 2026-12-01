"""Section 5.4: an answer is not always done. Add a done check."""

from collections.abc import Callable  # NEW: for the check's type

from llm import ModelClient

SYSTEM_PROMPT = """You help document a code branch. Each turn, reply with exactly one line
starting with ASK: (a question you need answered) or ANSWER: (your final answer)."""
NO_MORE_INFO = (
    "No more information is available. Answer with what you have."
)


# NEW: the default done check: any ANSWER counts.
def answer_given(text: str) -> bool:
    """Default done check: any ANSWER counts."""
    return True


# CHANGED: takes is_done, a function from the answer to
# True/False; returns (answer, reason) so we know which exit ended
# the run.
def run_loop(
    client: ModelClient,
    goal: str,
    is_done: Callable[[str], bool] = answer_given,
    max_steps: int = 8,
):
    """Loop until an ANSWER passes is_done or the cap."""
    # Stop condition: stop when an ANSWER passes is_done
    # (done), or after max_steps (cap). Nothing else ends the
    # run.
    # Start: the history holds only the goal.
    messages = [{"role": "user", "text": goal}]

    for step in range(1, max_steps + 1):
        # Ask the model; record its reply.
        reply = client.reply(SYSTEM_PROMPT, messages)
        messages.append({"role": "model", "text": reply.text})

        # Show the step.
        print(f"step {step}: {reply.text}")

        # Done? Then stop.
        # CHANGED: an ANSWER must also pass the check.
        if reply.text.startswith("ANSWER:") and is_done(reply.text):
            return reply.text, f"done at step {step}"

        # Not done: reply to it, and go round again.
        # NEW: a failed ANSWER gets different feedback
        # from an ASK.
        if reply.text.startswith("ANSWER:"):
            observation = "Not done: the answer does not meet the goal. Try again."
        else:
            observation = NO_MORE_INFO
        messages.append({"role": "user", "text": observation})

    # Out of steps: the cap.
    return None, f"step cap of {max_steps} reached"


if __name__ == "__main__":
    from scripted import ScriptedClient

    def names_both(text: str) -> bool:
        """Done only if both new functions are named."""
        return (
            "kind_already_applied" in text
            and "stack_discounts" in text
        )

    client = ScriptedClient(
        [
            "ANSWER: kind_already_applied",
            "ANSWER: kind_already_applied, stack_discounts",
        ]
    )
    print(
        "->",
        run_loop(
            client, "List the functions this diff adds.", names_both
        ),
    )
