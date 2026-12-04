"""The same agent on LangChain: the framework runs the loop that agent.py writes."""

from langchain_core.tools import StructuredTool

from tools import Tool, ToolError, run_tool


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


if __name__ == "__main__":

    def read_note(name: str) -> str:
        """Return one note by name."""
        if name != "welcome.txt":
            raise ToolError(f"{name} is not a file in this repository")
        return "Hello"

    ours = Tool.from_function(read_note)
    wrapped = to_langchain_tool(ours, {ours.name: ours})
    print(wrapped.name, list(wrapped.args))
    print(wrapped.invoke({"name": "welcome.txt"}))
    print(wrapped.invoke({"name": "missing.py"}))
    # The wrong type: who refuses it?
    try:
        wrapped.invoke({"name": 5})
    except Exception as exc:
        print(type(exc).__name__, "·", str(exc).splitlines()[0])
