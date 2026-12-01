"""Section 5.3: repeat the step in a loop, with a cap."""

from llm import ModelClient

SYSTEM_PROMPT = """You help document a code branch. Each turn, reply with exactly one line
starting with ASK: (a question you need answered) or ANSWER: (your final answer)."""
# NEW: what our code says when the model asks (it has no tools
# yet).
NO_MORE_INFO = (
    "No more information is available. Answer with what you have."
)


# NEW: the loop, as a function that takes any ModelClient.
def run_loop(client: ModelClient, goal: str, max_steps: int = 8):
    """Loop until an answer or the cap; return it, or None."""
    # Stop condition, written before the code: stop when an
    # ANSWER arrives (done), or after max_steps (cap). Nothing
    # else.
    # Start: the history holds only the goal.
    messages = [{"role": "user", "text": goal}]

    for step in range(1, max_steps + 1):  # at most max_steps calls
        # Ask the model; record its reply.
        reply = client.reply(SYSTEM_PROMPT, messages)
        # 1. Its reply goes into the list first...
        messages.append({"role": "model", "text": reply.text})

        # Show the step.
        print(f"step {step}: {reply.text}")

        if reply.text.startswith("ANSWER:"):
            return reply.text  # exit 1: done

        # 2. ...then our answer to its question, as the
        # next user turn.
        messages.append({"role": "user", "text": NO_MORE_INFO})

    # Out of steps: the cap.
    return None  # exit 2: the cap


if __name__ == "__main__":
    from scripted import ScriptedClient

    print("A model that asks once, then answers:")
    client = ScriptedClient(
        ["ASK: Which branch is this?", "ANSWER: two functions"]
    )
    print(
        "->", run_loop(client, "List the functions this diff adds.")
    )
    print("roles sent on the last call:", client.seen)

    print("\nA model that never answers, with a cap of 3:")
    client = ScriptedClient(["ASK: Is there a ticket?"])
    print("->", run_loop(client, "Cite the ticket.", max_steps=3))
