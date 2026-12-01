"""Step 1.1: our tools, wrapped for LangChain; our run_tool still does the work."""

from langchain_core.tools import StructuredTool

from autodocs_project.tools import Tool, run_tool


# NEW: one of our tools, as a LangChain tool.
def to_langchain_tool(tool: Tool, tools_by_name: dict[str, Tool]) -> StructuredTool:
    """Wrap one of our tools; run_tool keeps the same validation and errors-as-data."""

    def call(**kwargs) -> dict:
        """Run the tool through our own dispatcher."""
        return run_tool(tools_by_name, tool.name, kwargs)

    return StructuredTool.from_function(func=call, name=tool.name, description=tool.description,
                                        args_schema=tool.args_model)


def open_file(path: str) -> str:
    """Return a file's text (a stand-in for the demo)."""
    return f"(the text of {path})"


if __name__ == "__main__":
    ours = Tool.from_function(open_file)
    wrapped = to_langchain_tool(ours, {ours.name: ours})
    print(wrapped.name, "·", list(wrapped.args))
    print(wrapped.invoke({"path": "shoplite/services/pricing.py"}))
    try:
        wrapped.invoke({"path": 5})
    except Exception as exc:  # LangChain checks args_schema before calling our function
        print(type(exc).__name__, "·", str(exc).splitlines()[0])
