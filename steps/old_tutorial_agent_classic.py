"""The same script after the quick fix: the old agent classes imported from langchain-classic (demo script)."""
from importlib.metadata import version

from langchain_classic.agents import AgentExecutor, create_tool_calling_agent  # CHANGED


def build_agent(llm, tools, prompt):
    """Build the agent the 0.3 way: an agent plus an AgentExecutor that runs its loop."""
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, max_iterations=12)


print(f"imports OK on langchain {version('langchain')} with langchain-classic {version('langchain-classic')}")
