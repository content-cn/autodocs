"""The same agent on LangChain: the framework runs the loop that agent.py writes."""

import time
from collections.abc import Callable  # NEW

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import StructuredTool
from pydantic import BaseModel

from agent import SYSTEM_PROMPT, Limits, RunResult, short  # CHANGED
from config import API_KEY, MAX_OUTPUT_TOKENS, MODEL_NAME, REQUEST_TIMEOUT_S
from llm import Usage, cost_usd
from tools import Tool, run_tool


# One of our tools, dressed up as a LangChain tool.
def to_langchain_tool(tool: Tool, tools_by_name: dict[str, Tool]) -> StructuredTool:
    """Wrap one of our tools; run_tool keeps our checks and errors-as-data."""

    # **kwargs collects whatever named arguments are passed in.
    def call(**kwargs) -> dict:
        """Run the tool through our own run_tool."""
        return run_tool(tools_by_name, tool.name, kwargs)

    return StructuredTool.from_function(
        func=call,
        name=tool.name,
        description=tool.description,
        args_schema=tool.args_model,
    )


# LangChain's token counts, as our own Usage.
def usage_of(message: AIMessage) -> Usage:
    """Read the token counts of one model message."""
    meta = message.usage_metadata or {}
    # CHANGED: keep thinking and cached tokens apart, as our loop does.
    thinking = (meta.get("output_token_details") or {}).get("reasoning", 0)
    cached = (meta.get("input_token_details") or {}).get("cache_read", 0)
    return Usage(meta.get("input_tokens", 0), meta.get("output_tokens", 0) - thinking,
                 thinking, cached)


# The whole agent, built by the framework.
def run_langchain_agent(goal: str, tools: list[Tool], output_schema: type[BaseModel],
                        limits: Limits | None = None,
                        log: Callable[[str], None] = print) -> RunResult:  # CHANGED
    """Run the agent on create_agent, adding each step to the trace."""
    limits = limits or Limits()
    tools_by_name = {tool.name: tool for tool in tools}
    chat_model = init_chat_model(
        f"google_genai:{MODEL_NAME}",
        api_key=API_KEY,
        max_retries=2,
        timeout=REQUEST_TIMEOUT_S,
        max_output_tokens=MAX_OUTPUT_TOKENS,
    )
    step_cap = ModelCallLimitMiddleware(run_limit=limits.max_steps, exit_behavior="end")
    agent = create_agent(
        model=chat_model,
        tools=[to_langchain_tool(tool, tools_by_name) for tool in tools],
        system_prompt=SYSTEM_PROMPT,
        response_format=output_schema,
        middleware=[step_cap],
    )
    usage, trace, calls, errors, step = Usage(), [], 0, 0, 0
    started = time.monotonic()
    state: dict = {}

    # NEW: record a trace line and show it at once.
    def note(line: str) -> None:
        """Add one line to the trace."""
        trace.append(line)
        log(line)

    # CHANGED: stream the run, one update for each node that finishes.
    request = {"messages": [{"role": "user", "content": goal}]}
    for update in agent.stream(request, stream_mode="updates"):
        for node, changed in update.items():
            if not changed:
                continue
            state.update(changed)
            for message in changed.get("messages", []):
                if isinstance(message, AIMessage):
                    step += 1
                    usage.add(usage_of(message))
                    asked = ", ".join(c["name"] for c in message.tool_calls) or "answer"
                    note(f"step {step} · {node} · {asked}")
                elif isinstance(message, ToolMessage):
                    calls += 1
                    errors += str(message.content).startswith('{"error"')
                    note(f"step {step} · {message.name} → {short(message.content, 60)}")
    writeup = state.get("structured_response")
    reason = "done" if writeup else f"no answer within {limits.max_steps} model calls"
    note(f"finished in {time.monotonic() - started:.1f} s · {reason}")  # CHANGED
    return RunResult(writeup, reason, step, usage, cost_usd(MODEL_NAME, usage),
                     calls, errors, trace, {MODEL_NAME: usage})  # CHANGED
