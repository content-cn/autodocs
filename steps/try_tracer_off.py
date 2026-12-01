"""Demo (free): with no Langfuse keys the tracer does nothing, and the run still works.

Run: uv run python steps/try_tracer_off.py
"""

from autodocs_project.tracing import Tracer

tracer = Tracer(enabled=False)  # what you get when no keys are set
with tracer.run("autodocs demo", "document a branch") as finish:
    with tracer.model_call("gemini-3.5-flash-lite", 1) as observation:
        observation.update(input=["goal"], output="read_diff()")
    tracer.tool_call("read_diff", {}, {"result": "..."})
    finish(output="done")
tracer.flush()
print(f"tracing on: {tracer.client is not None}")
print("run finished without an account")
