# Session 5 storyline: the same loop on a framework

Sessions 1 to 4 built AutoDocs with a hand-written agent loop and all its safety parts: tools, a
contract, typed errors, retries, hard limits. Frameworks promise to do most of that for you. Today we
check that promise on our own agent: we build the same agent on LangChain, measure both on the same
branches, and see what happens when a framework upgrade breaks old code.

The question is not "which has fewer lines". It is: **what does the framework do that nobody asked for,
and what does it not do that we rely on?**

Each chapter below exists because the one before left a problem. Run commands from the project folder
(`~/Desktop/autodocs_project`). The finished code is in `src/autodocs_project/`. Files are named after
the module they build, numbered from 1 in the order they are built; `try_*.py` are small demos; the
`out_*.txt` files are their recorded outputs. Model name, key, prices, timeouts and folders always come
from `src/autodocs_project/config.py`.

## Chapter 0 · The starting point (Session 4, kept as it was)

`session4_final/cli.py` is the finished Session 4 command line, for reading only. It is the only
existing package file Session 5 changes (it gains `--engine`). `agent.py`, `llm.py`, `tools.py`,
`writeup.py`, `repo_tools.py` and `report.py` are not touched: the hand loop stays, and stays the default.

## Chapter 1 · Two engines, one branch
- **Problem:** is a framework worth it? Start from a result, not an opinion.
- **Run (needs the key, about $0.007 for both):**
  ```bash
  uv run python -m autodocs_project feat/review-moderation
  uv run python -m autodocs_project feat/review-moderation --engine langchain
  ```
  Same tools, same contract, two engines: about the same write-up (7 of 7 functions) and cost. Our
  `run_agent` is 66 lines; the framework's agent is one `create_agent` call.
- **Poll (don't answer yet):** which would you rather maintain, and what would you want to know first?
- **Next problem:** "fewer lines" is not evidence. What exactly does the framework replace?

## Chapter 2 · Two columns (no code)
- **Idea:** LangGraph runs LangChain's agents as a flowchart: state (the messages), nodes (the model,
  the tools), edges (what runs next), middleware (code around each call).
- **Task:** put each part of our loop next to the framework part that does the same job.
- **Finding:** most of it maps across. **Four rows have no match:** token budget, time limit, give-up
  rule, failure switch. LangChain's built-in middleware has no wall-clock or token-budget limit.
- **Next problem:** we are about to move to a framework that has no counterpart for four of our safety
  parts. Port anyway and see what that means in practice.

## Chapter 3 · The port
Build one step at a time: type the new lines, run, read the output, move on.

### Step 3.1 · Wrap our tools
- **Problem:** the framework needs its own tool type, but our validation and errors-as-data should stay.
- **Build:** `lc_1_wrap_tools.py`: `to_langchain_tool` wraps one of our tools as a `StructuredTool`: same
  name, description and argument model, and a function that calls our own `run_tool`.
- **Run (free):** `uv run python steps/lc_1_wrap_tools.py` (`out_lc_1_wrap_tools.txt`). A good call comes
  back as `{'result': …}`; `path=5` never reaches our function.
- **Run (free):** `uv run python steps/try_tool_node.py` (`out_try_tool_node.txt`). Inside an agent the
  model gets LangChain's own message, ending "Please fix the error and try again."
- **Discussion, who catches it?** LangChain does, before our `run_tool`. **Problem to show:** our run
  record counts tool errors by our `{"error": …}` shape, so this kind of error is not counted on this
  engine.
- **Next problem:** wrap works; now build the agent.

### Step 3.2 · The agent in one call
- **Build:** `lc_2_create_agent.py`: `usage_of` reads token counts from LangChain's messages;
  `run_langchain_agent` builds the chat model (`init_chat_model("google_genai:<model>")`, with our timeout
  and output cap from `config.py`) and the agent (`create_agent`: our system prompt, our `Writeup`
  contract as `response_format`, and `ModelCallLimitMiddleware` as the step cap), and runs it with `invoke`.
- **Run (needs the key, under $0.01):** `uv run python steps/try_lc_invoke.py`. A full write-up for
  `feat/coupon-stacking`.
- **Problem to show:** the trace has **one line**. `invoke` gives nothing until the run is over.
- **Next problem:** a run you can't watch is a run you can't debug.

### Step 3.3 · Streaming into the trace
- **Build:** `lc_3_stream.py` (= `src/autodocs_project/langchain_agent.py`): `agent.stream(…,
  stream_mode="updates")` yields one update per node as it finishes; each becomes a trace line. The
  command line gains `--engine` (`cli.py`; the hand loop stays the default).
- **Run (needs the key, about $0.004):**
  `uv run python -m autodocs_project feat/coupon-stacking --engine langchain`
- **Predict:** model, then tools, in turn, until a model update gives the answer. Two `open_file` lines
  under one step: the model asked for two at once; the tools node ran both and returned both results
  together, the Session 2 rule done by the framework.
- **Poll, keep or reject?** Add `SummarizationMiddleware` and `ModelRetryMiddleware` "while we're here".
  Reject: this session ports, it doesn't add, and retries already exist (Session 4 and
  `max_retries=2`); a second layer would multiply attempts.
- **Next problem:** one run proves nothing. Measure both engines on the same branches.

## Chapter 4 · Both engines, three branches
- **Problem:** impressions are not evidence.
- **Build:** `compare_1.py` (= `src/autodocs_project/compare.py`): two run records as one table, plus the
  tools each run called, in order.
- **Run (needs the key, about $0.02 for all six; records are in `runs/s5-hand` and `runs/s5-langchain`):**
  ```bash
  uv run python -m autodocs_project feat/coupon-stacking --out runs/s5-hand
  uv run python -m autodocs_project feat/coupon-stacking --engine langchain --out runs/s5-langchain
  # the same two for feat/review-moderation and fix/stock-race
  ```
- **Run (free):**
  ```bash
  uv run python -m autodocs_project.compare runs/s5-hand/feat_coupon-stacking.json runs/s5-langchain/feat_coupon-stacking.json
  uv run python -m autodocs_project.report runs/s5-hand
  uv run python -m autodocs_project.report runs/s5-langchain
  ```
- **Finding (our recording, 2026-11-27):** $0.00873 on the hand loop, $0.01014 on LangChain; 15 of 15 functions
  covered by both. On `feat/coupon-stacking` LangChain opened both changed files (1.6× the cost); the
  other two branches cost about the same. The ratio moves from run to run (1.6× to 2.4× in our
  recordings): it depends on how much the model chose to read, not on the framework. Your numbers will
  differ a little.
- **Problem to show (what the framework path doesn't do, read from `langchain_agent.py`):** only the step
  cap applies. No token budget, no time limit, no give-up guard, no failure switch, although the banner
  still prints the limits. It also chose for us: native structured output, its own argument check and
  error text, and `GOOGLE_API_KEY` is read before `GEMINI_API_KEY` when no key is passed (`unset` it).
- **Task:** three sentences for the team: what the framework does that nobody asked for, and what it
  doesn't do that we rely on.
- **Next problem:** frameworks change faster than your code.

## Chapter 5 · A breaking framework change
- **Problem:** a teammate's script, written last year from a LangChain 0.3 tutorial with `AgentExecutor`,
  breaks when the project upgrades to 1.5.0.
- **Run (free, no model call):** `bash steps/try_upgrade_break.sh` (recorded in `out_upgrade_break.txt`):
  works on 0.3.30; `ImportError: cannot import name 'AgentExecutor'` on 1.5.0; works again with
  `langchain-classic` 1.0.8 (`old_tutorial_agent.py`, `old_tutorial_agent_classic.py`).
- **Vote, quick fix or proper fix?** Read the release notes first (`docs.langchain.com/oss/python/releases/langchain-v1`
  and `…/migrate/langchain-v1`: the old classes moved to `langchain-classic`, new agents use
  `create_agent`). Take the quick fix to unblock the team today, then plan the proper fix: move the
  script to `create_agent`, as Chapter 3 did.

## Chapter 6 · The bill
- **Poll again:** which engine would you maintain now, and what would make you switch?
- **Answer:** a framework earns its place when you need what it adds and would otherwise build it
  yourself: persistence across runs, pausing for a person, streaming to a UI, many agents in one graph.
  Not to save fifty lines. Whatever you adopt, check its column against yours: here, four safety rows had
  no counterpart.

## The finished code

| Step file | Equals | Chapter |
|---|---|---|
| `lc_3_stream.py` | `src/autodocs_project/langchain_agent.py` | 3 |
| `compare_1.py` | `src/autodocs_project/compare.py` | 4 |

`lc_1_wrap_tools.py` and `lc_2_create_agent.py` are earlier points of `langchain_agent.py`.
`bash steps/check_steps.sh` checks the table and that every file compiles. `session4_final/cli.py` is
the only earlier-session file kept here: it shows `cli.py` as it was before `--engine`.

## Which files each chapter uses

| Chapter | Step files (build) | Demo scripts (run) | Recorded outputs | Package files it changes |
|---|---|---|---|---|
| 0 · Starting point | `session4_final/cli.py` (read only) | none | none | none |
| 1 · Two engines | none | the command line | none | none |
| 2 · Two columns | none | none | none | none |
| 3 · The port | `lc_1_wrap_tools.py`, `lc_2_create_agent.py`, `lc_3_stream.py` | `try_tool_node.py`, `try_lc_invoke.py` | `out_lc_1_wrap_tools.txt`, `out_try_tool_node.txt` | new `langchain_agent.py`; `cli.py` gains `--engine`; `pyproject.toml`, `requirements.txt` gain the framework packages |
| 4 · Three branches | `compare_1.py` | `compare`, `report` | `runs/s5-hand/`, `runs/s5-langchain/` | new `compare.py` |
| 5 · Breaking change | none | `old_tutorial_agent.py`, `old_tutorial_agent_classic.py`, `try_upgrade_break.sh` | `out_upgrade_break.txt` | none |
| 6 · The bill | none | none | none | none |

## Three rules to remember
1. Map before you migrate: check every column of yours against the framework's.
2. Measure engines with run records, on the same inputs.
3. Read the release notes before changing code.
