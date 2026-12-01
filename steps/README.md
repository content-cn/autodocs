# Session 2 storyline: giving the agent tools

Session 1 ended with a loop that can think but cannot look at anything.
Session 2 gives it **tools**. Each step below exists because the step before
it left a problem or a missing piece. Run every file from this folder:
`uv run python <file>.py`. Model name and API key always come from `config.py`.

## The starting point (Session 1, kept as it was)

Three files in this folder are the finished Session 1 build, and every
Session 2 step builds on them:

- `config.py`: the API key, the model name and the prices (Session 2 adds one line, `PRACTICE_ROOT`).
- `llm.py`: the Session 1 model interface (`GeminiClient`, text in and text out).
- `agent.py`: the Session 1 loop (`ASK:` / `ANSWER:`, done check with an honest exit, step cap).

The numbered files are Session 2 only. Numbering restarts at 1 for each
family: `agents_N.py` (the loop), `llm_N.py` (the model interface),
`tools_N.py` (the tool), `practice_tools_N.py` and `breaks_N.py`. The
story below says in which order to read and run them. The finished
files are copied into `src/autodocs_project/` as `tools.py`, `llm.py`,
`practice_tools.py` and `agent.py` (with `config.py`), and the imports are
renamed to those package names.

## Theory used in this session

**Tool (function calling).** The model cannot run code. It can only reply
with a request: "call `count_lines` with `path='app/main.py'`". A tool call has
four parts: the **declaration** (name, description and argument schema we show
the model), the **call** (the model's request, which is only data), the
**result** (what our code returns after running the function) and the **next
turn** (the model reads the result and answers or asks again). The model sees
the declaration and the results; **our code** runs the function.

---

## Step 1 · `agents_1.py`: the loop with no tools
1. **What we build.** We start from Session 1's finished loop (`agent.py`)
   and ask it something only the repository can answer: what a branch changed.
2. **Theory.** An agent loop that cannot act can only think about what it was
   given. To learn something new, the model needs our code to run something
   real and bring the result back.
6. **Problem.** The model asks a question (`ASK:`), the only reply our code has
   is a sentence we wrote in advance, so it answers "I do not have access". We
   need a way for the model to ask for real work, and for our code to do it.

## Step 2 · `tools_1.py`: a typed function describes itself
1. **What we build.** The first half of a tool: what the model will be shown.
2. **Theory.** The model needs a name, a description and the shape of the
   arguments. A Python function already has all three: the name, the
   docstring, and the type hints. pydantic's `create_model` turns the hints into
   a JSON Schema, so we never write the schema by hand or type anything twice.
6. **Problem.** This only prints a schema. We need something reusable that holds
   the name, description, schema and the function together, and that is strict.

## Step 3 · `tools_2.py`: the `Tool` class
1. **What we build.** `Tool.from_function(fn)`: one typed function in, one tool out.
2. **Theory.** A `@classmethod` is a second way to build an object. `StrictArgs`
   forbids extra fields and refuses silent conversions (`"1"` to `1`), because a
   model's arguments are untrusted input. A function with no type hint or no
   docstring cannot be described, so it is refused **when the tool is built**.
6. **Problem.** The tool is described, but nothing checks the arguments the model
   sends or runs the function. We need a safe way to run it.

## Step 4 · `tools_3.py`: check first, run second
1. **What we build.** `run_tool(tools, name, args)`.
2. **Theory.** The arguments come from the model, so they are checked before
   the function runs. If they are wrong, nothing runs and the error text goes
   back to the model as the tool's result: it can read it and try again. An
   unknown tool name is handled the same way. The loop never crashes on a bad call.
6. **Problem.** Our tools so far return fixed numbers. We need tools that really
   read something, without being able to read everything.

## Step 5 · `practice_tools_1.py`: two real tools
1. **What we build.** `count_lines` and `list_directory`, which read only the
   `practice/` folder (kept outside `steps/`, like the ShopLite repo).
2. **Theory.** A tool that reads files must stay inside its workspace: `safe_path`
   resolves the path and refuses it if it points outside `practice/`. A missing
   file returns `-1` or an empty list for now (Session 4 replaces this with proper
   error results).
6. **Problem.** We have tools, but the model interface (`llm.py`, Session 1)
   can only send text and read text. It cannot offer tools or read a call back.

## Step 6 · `llm_1.py`: offer the tools, read the calls
1. **What we build.** The model interface learns three new things: `ToolCall`
   (one request from the model), `Message` (one entry in the conversation: user
   text, a model turn with calls, or tool results) and `reply(..., tools)`.
2. **Theory.** Session 1's messages were `{"role", "text"}` dictionaries. A model
   turn can now hold calls, so history becomes a list of `Message` objects.
   `to_tools` declares each tool in Gemini's format. We switch the SDK's
   automatic function calling **off**, because the loop that runs tools is what
   we are writing. The call comes back as plain data in the reply, and nothing runs.
6. **Problem.** The model now asks for the tools. The loop does not know it
   yet, and has no `Message` history of its own.

## Step 7 · `agents_2.py`: the loop offers tools
1. **What we build.** The loop takes `tools`, keeps `Message` history, and shows
   each call it asks for. For now it stops as soon as the model asks.
2. **Theory.** The system prompt changes: the model no longer writes `ASK:` or
   `ANSWER:` lines. It asks for tools by calling them, and it answers by
   replying with text and no call. It is told to ask for independent tools
   together (parallel calls). The done check now applies to a reply with no call.
6. **Problem.** The model asks for `count_lines` twice, in one turn, and the loop
   stops. We need to run every call and send the answers back, and the
   interface does not yet know how to send results.

## Step 8 · `llm_2.py`: send the results back
1. **What we build.** `to_contents` now sends model turns and tool results.
2. **Theory.** Results go back as `FunctionResponse` parts. **All the results of
   one model turn go back together, in one message, and each carries the `id` of
   the call it answers**: Gemini 3 matches results to calls by id. The model's
   own turn is sent back unchanged (`raw`) because it holds thought signatures
   the API requires.
6. **Problem.** The interface can send results. The loop does not yet produce any.

## Step 9 · `agents_3.py`: run every call, send all the results
1. **What we build.** The finished loop. Copied to `src/autodocs_project/agent.py`
   with `config.py`, `tools.py` (from `tools_3.py`), `llm.py` (from `llm_2.py`) and
   `practice_tools.py` (from `practice_tools_1.py`).
2. **Theory.** The tool step: when the reply has calls, run each with `run_tool`,
   put all the results in **one** `tool` message, and go round again (`continue`).
   The stop condition from Session 1 is unchanged: done (a reply with no call that
   passes the done check) or the step cap. A run that is stuck calling tools
   still ends at the cap.
6. **Problem.** It works. But a working run only shows the tool when everything
   is right. The next steps break it on purpose, to see where each failure shows.

## Step 10 · `practice_tools_2.py`: a third tool to break
1. **What we build.** `show_line(path, line_number)`, whose docstring says
   "line_number starts at 1". The code and the description agree, for now.
   This file replaces `src/autodocs_project/practice_tools.py`; the agent still
   offers only the two tools of Step 5, and `show_line` is used by the demos.
2. **Theory.** Tools fail in different places, and the place decides who notices.
   We break this one three ways.

## Step 11 · `breaks_1.py`: what code catches (no model)
1. **What we build.** Breaks 1 and 2, with `run_tool` and `Tool.from_function`.
2. **Theory.** Break 1, **wrong type**: strict mode refuses `"1"` for an int; the
   same model without `strict` quietly accepts it. Caught when the arguments
   are checked. Break 2, **no type hint**: there is no schema, so the tool
   refuses to be built. Caught before any model call.
6. **Problem.** Break 3, a **wrong description**, passes both checks: the
   arguments are valid. The call `show_line(path, 0)` simply returns an empty
   string. Code cannot see that the description lies.

## Step 12 · `breaks_2.py`: the wrong description, with the model
1. **What we build.** The same question twice: first with a docstring that says
   "line_number starts at 0", then with the true one.
2. **Theory.** The description is the only thing the model reads about a tool,
   so it believes it. Model output varies between runs, so the guide keeps
   recorded runs; here you run it live.
6. **Problem.** With the wrong description the model asks for line 0 and
   confidently answers that the first line is empty. Nothing was caught, and
   only a person reading the answer can tell. The lesson: code checks the shape
   of the arguments, **only you check that the description is true**.

## Step 13 · `breaks_3.py`: a lost result
1. **What we build.** A client (a subclass in the demo only) that sends back just
   the first result of each batch, next to the correct client, on the same question.
2. **Theory.** Why every call needs its result, in one message.
6. **Problem.** No error is raised. The model quietly asks again for the result it
   never received: one extra step and the tool runs twice ($0.00045 against
   $0.00031 here). For `count_lines` that is harmless. For a tool that writes,
   it would write twice.

## Step 14 · `breaks_4.py`: a tool that answers -1
1. **What we build.** A question about a file that does not exist.
2. **Theory.** `count_lines` returns `-1` for a missing file. The model has
   to work out what `-1` means, using another tool to check. The run succeeds
   here, but only because the model did extra work. That is why
   `docs/tool-standard.md` rule 6 says a throwaway tool may do this and a real
   one must return a named error (Session 4).

## End of the session
The six rules in `docs/tool-standard.md` are written from what Steps 11 to 14
showed. The two Session 2 rows are in `reports/slot1-report.md`.
