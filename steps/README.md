# Session 3 storyline: output your code can trust

Session 2 ended with a loop that can use tools, but only on a practice
folder, and whose final answer is prose written for a person.
Session 3 gives AutoDocs its real job: document a real branch of ShopLite,
and answer in a shape that code can check. Each step below exists because
the step before it left a problem or a missing piece. Run every file from
this folder: `uv run python <file>.py`. Model name, API key and folders
always come from `config.py`.

## The starting point (Session 2, kept as it was)

Four files in this folder are the finished Session 2 build, and every
Session 3 step builds on them:

- `config.py`: the API key, the model name and the prices. Session 3 changes it in three ways: a missing key no longer stops the import (the command line checks it), `PRACTICE_ROOT` is gone with the practice tools, and four lines are new (`PROJECT_ROOT`, `SHOPLITE_REPO`, `WORK_ROOT`, `RUNS_DIR`).
- `llm.py`: the Session 2 model interface (`GeminiClient`, tool calls and tool results).
- `tools.py`: the Session 2 tool (`Tool.from_function`, `StrictArgs`, `run_tool`). It stays as it is.
- `agent.py`: the Session 2 loop (`run_loop`). Its demo for the practice folder is removed, because the practice tools are retired in this session.

The numbered files are Session 3 only. Numbering restarts at 1 for each
family: `prose_N.py`, `writeup_N.py` (the contract), `llm_N.py` (the model
interface), `ast_N.py`, `repo_tools_N.py` (the workspace and the three real
tools), `agents_N.py` (the loop), `breaks_N.py`, and `cli_N.py`.
The story below says in which order to read and run them. The finished
files are copied into `src/autodocs_project/` as `llm.py` (from `llm_1.py`),
`writeup.py` (from `writeup_2.py`), `repo_tools.py` (from `repo_tools_5.py`),
`agent.py` (from `agents_1.py`), and `cli.py` (from `cli_3.py`), next to `config.py` and `tools.py`, and the imports are
renamed to those package names. `practice_tools.py` leaves the package.

## Theory used in this session

**Output contract.** A typed schema for an agent's final answer: field
names, types, which fields are required, and a description of each. The
model is asked to answer in that shape (structured output), and our code
checks the answer before using it. The provider enforces the **shape**;
only our code and a person can check the **content**. Uncertainty gets
its own required field, because a word inside a sentence is not something
code can check.

**Workspace.** An agent that changes files does it in a fresh clone of the
repository, under `.work/`, never in the original. It proposes; a person applies.

---

## Step 1 · `prose_1.py`: parse the prose
1. **What we build.** A parser for the loop's pull request description,
   written with a regular expression, and run on three real answers the loop gave.
2. **Theory.** AutoDocs' next job needs the list of functions a branch
   changes, in code. The loop already writes a good description, so the
   obvious move is to read the functions out of it. A regular expression
   (`re`) is a pattern that matches text, so we write one for the layout we saw.
6. **Problem.** It finds 4 of 4 on the answer it was written from, then 0 on
   the next branch (the functions sat under section headings), then 0 on a
   rerun of the first branch (the brackets were gone). Nothing crashed: a
   parser for prose fails silently, and an empty list looks exactly like a
   branch with no changes. Code needs a contract, not a guess about the format.

## Step 2 · `writeup_1.py`: the contract
1. **What we build.** `FunctionNote` (one changed function) and `Writeup` (the
   whole answer), as pydantic models.
2. **Theory.** The answer's shape is written once, in code, where both the
   model (through the schema) and our checks can use it. `Field(description=...)`
   becomes part of the JSON schema, so the model reads it, just as it reads a
   tool's docstring. With no default a field is required, so a missing field
   is an error we see. `could_not_determine` is Session 1's honest exit, now a
   box in the form.
6. **Problem.** The contract exists only in our code. The model has not been
   asked to answer in it yet.

## Step 3 · `llm_1.py`: ask Gemini for that shape
1. **What we build.** The model interface gets an optional `output_schema`
   argument on `reply`.
2. **Theory.** With a schema, the request asks Gemini for JSON
   (`response_mime_type`) in the schema's shape (`response_schema`), and the
   SDK turns the pydantic class into JSON Schema. The reply is still text.
   Our code loads it with `model_validate_json`, and that decides whether the
   answer counts. The provider does not promise the content is true.
6. **Problem.** The model can now answer in the contract. It still has nothing
   to read: the loop has no tool that looks at a real branch.

## Step 4 · `ast_1.py`: Python reads Python
1. **What we build.** A warm-up, unrelated to AutoDocs: find a function and its
   docstring with the standard library.
2. **Theory.** `ast.parse` turns source code into a tree, so code can find a
   function and read or edit its docstring without regular expressions. The
   tools in the next steps use the same calls.
6. **Problem.** Nothing here touches a repository yet. Next, a safe place to work.

## Step 5 · `repo_tools_1.py`: a workspace, a safe copy
1. **What we build.** A `Workspace` class: a fresh `git clone` of the target
   repository, at the branch, under `.work/`.
2. **Theory.** The agent will change files. Doing it in a clone means the
   original is never touched, and each run starts clean (an old clone is
   deleted first). `subprocess.run` runs git; `changed_files` asks git for the
   files changed since the branch left `main`; `resolve` is Session 2's
   `safe_path` again: it refuses any path outside the clone.
6. **Problem.** We can list the changed files, but the model cannot read the
   diff or open a file yet.

## Step 6 · `repo_tools_2.py`: two read-only tools
1. **What we build.** `make_repo_tools`, which builds `read_diff` and
   `open_file` for one workspace.
2. **Theory.** Functions defined inside another function can use its
   variables, so each tool is bound to one clone without a global variable.
   Both are built with `Tool.from_function` and meet the tool standard:
   every text a tool returns is bounded (`MAX_DIFF_CHARS`, `MAX_LINES_PER_READ`),
   because every character is input tokens on the next call, and a bad path
   comes back as a result starting `error:`, not a crash.
6. **Problem.** The agent can read, but a missing or wrong docstring can only
   be reported, not fixed.

## Step 7 · `repo_tools_3.py`: the first tool that changes a file
1. **What we build.** `write_docstring`, and two helpers: `find_function` (a
   function or `Class.method` in a syntax tree) and `set_docstring` (replace or
   insert the docstring line).
2. **Theory.** A tool that changes files needs the most checks. It edits only
   files changed on the branch, refuses a file that does not parse, refuses a
   function that does not exist, and parses the new text before writing it, so
   it never writes a file that no longer parses. It writes in the clone only.
6. **Problem.** The model tells us which functions it thinks the branch
   changed. We cannot check that list against anything the model did not write.

## Step 8 · `repo_tools_4.py`: which functions really changed
1. **What we build.** `changed_functions`, which compares each function's code
   on the branch and on `main`, and `docstring_patch`, the agent's edits as a diff.
2. **Theory.** A function counts as changed if its code differs once the
   docstring is ignored (`functions_in`). The list comes from the code, not
   from a model, so the report can measure coverage against it. Files that do
   not parse are listed, not hidden. The docstring edits are kept as a diff for
   a reviewer: AutoDocs proposes, a person applies.
6. **Problem.** We have the contract, the model call and the tools. Nothing
   joins them into a run.

## Step 9 · `agents_1.py`: done when the answer fits
1. **What we build.** The Session 2 `run_loop` becomes `run_agent`, with a
   new system prompt for the real job and a `RunResult` that records how the run ended.
2. **Theory.** A reply with no tool call is the final answer, and it must fit
   the contract: `output_schema.model_validate_json`. An answer that does not
   fit is not a result; the run ends with no write-up and the stop reason says
   so. The stop condition is the Session 2 one with a stronger done check: done
   (a reply with no call that fits) or the step cap.
6. **Problem.** It works, but only from Python code. A person needs a command to run.

## Step 10 · `cli_1.py`: the command line, and the first run
1. **What we build.** `python cli_1.py <branch>`: it makes the workspace, runs
   the agent and saves a run record (`.json`) and a pull request description (`.md`).
2. **Theory.** The record holds usage, cost, the changed functions, the write-up,
   the docstring patch and the trace, and no key. The command checks the key
   first and exits with 2 if it is missing. Read the run before trusting it:
   can anything write outside `.work/`? (No: `resolve` refuses, and only
   changed files are edited.) Should AutoDocs commit its fixes to the original
   repository? No: it proposes, and the patch is in the record.
6. **Problem.** It works on `feat/coupon-stacking`: all 4 changed functions are
   in the write-up. Next we try a branch with an empty function.

## Step 11 · `breaks_1.py`: an empty function the contract lets through
1. **What we build.** Two recorded answers about `score_review_text` on
   `feat/review-moderation`, a function whose body is only `...` and whose
   docstring was deleted. No model is called.
2. **Theory.** The answer fits the contract both times, so the run is "done".
   The model said it in a word inside a sentence ("Placeholder", "Stub"), and
   in the same sentence invented "a moderation model". `could_not_determine`
   is empty. Code cannot act on a word in a sentence.
6. **Problem.** Did the agent tell us the function is empty? In words, sort of;
   for code, no. The fix is the contract, not a sterner prompt.

## Step 12 · `writeup_2.py`: a required status for every function
1. **What we build.** A `body` field on `FunctionNote`: one of `implemented`,
   `empty` or `not read`.
2. **Theory.** `typing.Literal[...]` means only these exact strings; in the
   schema it becomes a list of allowed values. The field is required, so the
   model must say, for every function, whether it read a real body, and code
   can check `body == "empty"`. Anything else breaks the contract.
6. **Problem.** The field exists, but the Markdown the command writes does not
   show it yet.

## Step 13 · `cli_2.py`: show the status
1. **What we build.** The same command line with the body status in each
   function line of the write-up, e.g. `` `...::score_review_text` (empty) ``.
2. **Theory.** The field, the Markdown and the tests change together, so a
   reader of the pull request sees which functions were empty or not read.
6. **Problem.** One run is a demo. A release is a table someone else can check.

## Step 14 · `repo_tools_5.py` and `cli_3.py`: a docstring map in the run record
1. **What we build.** `Workspace.docstring_status()`, and one new key, `docstrings`,
   in the run record. For every changed function it gives `path::function` and a
   status: `added`, `updated`, `missing` or `unchanged`, with the docstring text
   (an `updated` entry also keeps the `previous` text).
2. **Theory.** The status is read from the code, never from the model: the
   docstrings in the branch as cloned are compared with the docstrings after the
   run. The model's own `docstring_updated` flag is a claim; this map is a check.
   What the code cannot judge is whether a docstring is **right**. A function that
   changed behaviour and kept its old docstring shows as `unchanged`, and only a
   person reading the write-up against the code catches it.
6. **Problem.** Nothing is left to build. Copy the finished files into the
   package (see `commands.md`), run the three class branches, and read each write-up
   and each `docstrings` entry.

## End of the session
The finished files are in `src/autodocs_project/`; run them with
`uv run python -m autodocs_project <branch>`. The tests are in `tests/`
(`uv run pytest`, 26 tests). The rule from Step 9 is added to
`docs/stop-condition.md` (rule 4), and the three class branches are in
`reports/slot1-report.md` with the judgement on invented content, and each run record in `runs/` holds the `docstrings` map. The one
thing to remember: **ask for a shape, check it in code, give uncertainty its
own required field, and ship with numbers.**
