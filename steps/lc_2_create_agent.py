"""Step 1.2: the same agent on create_agent, run in one call."""

import time
from collections.abc import Callable

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import StructuredTool
from pydantic import BaseModel

from autodocs_project.agent import SYSTEM_PROMPT, Limits, RunResult, short
from autodocs_project.config import MAX_OUTPUT_TOKENS, REQUEST_TIMEOUT_S
from autodocs_project.llm import Usage, cost_usd
from autodocs_project.tools import Tool, run_tool


def to_langchain_tool(tool: Tool, tools_by_name: dict[str, Tool]) -> StructuredTool:
    """Wrap one of our tools; run_tool keeps the same validation and errors-as-data."""

    def call(**kwargs) -> dict:
        """Run the tool through our own dispatcher."""
        return run_tool(tools_by_name, tool.name, kwargs)

    return StructuredTool.from_function(func=call, name=tool.name, description=tool.description,
                                        args_schema=tool.args_model)


# NEW: token counts from LangChain's messages, as our Usage.
def usage_of(message: AIMessage) -> Usage:
    """Read token counts from LangChain's usage_metadata."""
    meta = message.usage_metadata or {}
    # LangChain's output_tokens already include reasoning (thinking), as our Usage does.
    return Usage(input_tokens=meta.get("input_tokens", 0),
                 output_tokens=meta.get("output_tokens", 0))


# NEW: the agent is one create_agent call.
def run_langchain_agent(api_key: str, model: str, goal: str, tools: list[Tool],
                        output_schema: type[BaseModel], limits: Limits | None = None,
                        log: Callable[[str], None] = print) -> RunResult:
    """Run the agent on create_agent and return the same RunResult as run_agent."""
    limits = limits or Limits()
    tools_by_name = {tool.name: tool for tool in tools}
    chat_model = init_chat_model(  # the provider string keeps this provider-agnostic
        f"google_genai:{model}", api_key=api_key, max_retries=2,
        timeout=REQUEST_TIMEOUT_S, max_output_tokens=MAX_OUTPUT_TOKENS)
    agent = create_agent(
        model=chat_model,
        tools=[to_langchain_tool(tool, tools_by_name) for tool in tools],
        system_prompt=SYSTEM_PROMPT,
        response_format=output_schema,
        middleware=[ModelCallLimitMiddleware(run_limit=limits.max_steps, exit_behavior="end")],
    )
    usage, trace, counts, step = Usage(), [], {"calls": 0, "errors": 0}, 0
    started = time.monotonic()
    # NEW: run the whole agent in one call, and read the messages afterwards.
    final_state = agent.invoke({"messages": [{"role": "user", "content": goal}]})
    for message in final_state["messages"]:
        if isinstance(message, AIMessage):
            step += 1
            usage.add(usage_of(message))
        elif isinstance(message, ToolMessage):
            counts["calls"] += 1
            counts["errors"] += str(message.content).startswith('{"error"')
    writeup = final_state.get("structured_response")
    elapsed = time.monotonic() - started
    reason = "done" if writeup else f"no structured answer (model call limit {limits.max_steps})"
    trace.append(f"finished in {elapsed:.1f} s · {reason}")
    return RunResult(writeup, reason, step, usage, cost_usd(model, usage), counts["calls"],
                     counts["errors"], trace)
