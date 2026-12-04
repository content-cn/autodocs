"""The same agent on LangChain: the framework runs the loop that agent.py writes."""

import time  # NEW

from langchain.agents import create_agent  # NEW
from langchain.agents.middleware import ModelCallLimitMiddleware  # NEW
from langchain.chat_models import init_chat_model  # NEW
from langchain_core.messages import AIMessage, ToolMessage  # NEW
from langchain_core.tools import StructuredTool
from pydantic import BaseModel  # NEW

from agent import SYSTEM_PROMPT, Limits, RunResult  # NEW
from config import API_KEY, MAX_OUTPUT_TOKENS, MODEL_NAME, REQUEST_TIMEOUT_S  # NEW
from llm import Usage, cost_usd  # NEW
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


# NEW: LangChain's token counts, as our own Usage.
def usage_of(message: AIMessage) -> Usage:
    """Read the token counts of one model message."""
    meta = message.usage_metadata or {}
    return Usage(meta.get("input_tokens", 0), meta.get("output_tokens", 0))


# NEW: the whole agent, built by the framework.
def run_langchain_agent(goal: str, tools: list[Tool], output_schema: type[BaseModel],
                        limits: Limits | None = None) -> RunResult:
    """Run the agent on create_agent and return the same RunResult as run_agent."""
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
    # One call runs the whole agent and returns where it ended up.
    state = agent.invoke({"messages": [{"role": "user", "content": goal}]})
    for message in state["messages"]:
        if isinstance(message, AIMessage):
            step += 1
            usage.add(usage_of(message))
        elif isinstance(message, ToolMessage):
            calls += 1
            errors += str(message.content).startswith('{"error"')
    writeup = state.get("structured_response")
    reason = "done" if writeup else f"no answer within {limits.max_steps} model calls"
    trace.append(f"finished in {time.monotonic() - started:.1f} s · {reason}")
    return RunResult(writeup, reason, step, usage, cost_usd(MODEL_NAME, usage),
                     calls, errors, trace)


if __name__ == "__main__":
    # CHANGED: run the new engine on one branch.
    from config import SHOPLITE_REPO, WORK_ROOT
    from repo_tools import Workspace, make_repo_tools
    from writeup import Writeup

    workspace = Workspace(
        str(SHOPLITE_REPO), "feat/coupon-stacking", "main", WORK_ROOT / "demo"
    )
    run = run_langchain_agent(
        "Document the branch 'feat/coupon-stacking' (compared with 'main').",
        make_repo_tools(workspace),
        Writeup,
    )
    print(run.trace[-1])
    print(run.writeup.title if run.writeup else "no write-up")
    print(f"{run.steps} steps · {run.tool_calls} tool calls · ${run.cost_usd:.5f}")
