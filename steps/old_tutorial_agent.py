"""A teammate's agent script, written last year from a LangChain 0.3 tutorial (demo script)."""
from importlib.metadata import version

from langchain.agents import AgentExecutor, create_tool_calling_agent


def build_agent(llm, tools, prompt):
    """Build the agent the 0.3 way: an agent plus an AgentExecutor that runs its loop."""
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, max_iterations=12)


print(f"imports OK on langchain {version('langchain')}")
