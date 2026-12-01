"""A stand-in for the model: it replays fixed replies and costs nothing."""

from llm import ModelReply, Usage


class ScriptedClient:
    """Replies with the scripted lines in order; the last one repeats."""

    model = "gemini-3.5-flash-lite"  # priced like the real model

    def __init__(self, replies: list[str]):
        """Keep the replies to play back."""
        self.replies = replies
        self.calls = 0

    def reply(
        self, system: str, messages: list[dict]
    ) -> ModelReply:
        """Return the next reply, with a pretend usage that grows."""
        # roles it was sent
        self.seen = [m["role"] for m in messages]

        text = self.replies[min(self.calls, len(self.replies) - 1)]
        self.calls += 1

        # more messages, more input
        tokens = 2500 + 30 * len(messages)

        # Hand back the text and its usage.
        return ModelReply(text, Usage(tokens, 10))

    def count_tokens(self, messages: list[dict]) -> int:
        """Not needed by the loop."""
        return 0
