# Session 4 storyline: when things go wrong

Session 3 ended with AutoDocs v1: three tools on a clone of ShopLite, an answer checked against a
contract, a run record. It works when everything goes right. Today it meets the real world.

A teammate runs it on `chore/reports-refactor`. One changed file, `shoplite/services/reports/stock.py`,
has a syntax error. v1 still calls `low_stock` "implemented", from the function's name alone, and
says nothing. On another day the provider answers 503 "high demand", and v1 stops with a traceback
and leaves no record. Four kinds of failure, four mechanisms:

| Failure | Example | What handles it |
|---|---|---|
| Bad input | no key, branch `feat/nope`, nothing to document | refuse **before** any spending |
| A tool fails | a file is missing, a file doesn't parse | return it to the model **as data**; code corrects what it knows for certain |
| The provider fails | 503, 400, 429 | **type** each error; retry only what time can fix |
| The run won't stop | too many steps, tokens or seconds, every tool failing | **hard limits**, each with its own stop reason |

Each chapter below exists because the one before left a problem. Run commands from the project folder
(`~/Desktop/autodocs_project`). The finished code is in `src/autodocs_project/`. Files are named after the
module they build, numbered from 1 in the order they are built (`llm_1_typed_errors.py`, then `llm_2_….py` if it
changed again); `tryN_*.py` runs chapter N. Model name, key, prices,
retry settings and folders always come from `src/autodocs_project/config.py`.

## Chapter 0 · The starting point (Session 3, kept as it was)

`session3_final/` holds the finished Session 3 files, for reading only (`config`, `llm`, `tools`,
`writeup`, `repo_tools`, `agent`, `cli`). Nothing in it is run. Session 4 changes each of them.

## Chapter 1 · Check before spending
- **Problem:** a run that can't succeed still costs money: no key, an unpriced model, a wrong branch, a branch with no changes.
- **Build:** `cli_1_check_inputs.py` adds `InputError` and `validate()`: key, priced model, limits, repository, both branches, a non-empty diff. `main` prints `Not started: …` and exits with code 2.
- **Run (free):** `uv run python steps/try1_check_inputs.py` → four refusals, no model call (`out_try1_check_inputs.txt`).
- **Next problem:** inside a run, a tool can still throw.

## Chapter 2 · Errors are data
- **Problem:** one failed tool call kills the whole run.
- **Build:** `tools_1_errors_as_data.py`: `ToolError` for expected failures, and `run_tool` turns any exception into `{"error": …}`. `agent_1_tool_errors.py`: the loop counts tool errors, and the prompt says what to do with one: try another way once, then record it and carry on.
- **Run (free):** `uv run python steps/try2_errors_as_data.py` (`out_try2_errors_as_data.txt`).
- **Next problem:** the model still guesses about a file it could not read.

## Chapter 3 · Facts beat guesses
- **Problem:** `low_stock` is "implemented" although its file doesn't parse, and nothing says so.
- **Build:** `repo_tools_1_parse_notes.py`: `parse_problem` says whether a Python file parses; `read_diff` and `open_file` add a note naming files that don't. It also carries the Session 3 docstring map (`docstring_status`), the code's own record of which changed functions have a docstring. `writeup_1_facts.py`: a fourth body status, `file does not parse`, and `correct_against_facts`, which overrides the model only where code knows for certain and records each correction.
- **Run (free):** `uv run python steps/try3_warm_up.py` (the parser reports the line), then `steps/try3_corrections.py`.
- **Run (with key, about $0.003):** `uv run python -m autodocs_project chore/reports-refactor`. `low_stock` now reads `file does not parse`; the record has `corrections` and `docstrings`.
- **Next problem:** provider errors are all treated the same. Also: don't wrap the whole run in `try/except` and rerun it. It retries bad input like busy servers, multiplies the bill, and hides the cause.

## Chapter 4 · Typed errors, and retries for temporary errors only
- **Problem:** a 503 is worth retrying, a 400 never, and a 429 means "wait a minute" or "come back tomorrow".
- **Build:** `config_1_settings.py`: the retry policy joins the other settings in `config.py` (retry 408, 500, 502, 503, 504; 3 attempts; 60 s timeout; a 4,096-token cap per call). `llm_1_typed_errors.py`: one exception class per failure, `classify_429`, a client with the timeout and the named retry codes, and `call`, which maps the SDK's errors to ours.
- **Run (free):** `uv run python steps/try4_classify_429.py` → `RateLimited` and `QuotaExceeded`.
- **Next problem:** someone will say "let's retry everything, to be safe".

## Chapter 5 · Retrying a 400
- **Problem:** add 400 to the retry list and see what it buys.
- **Run (with key, no cost: rejected requests aren't billed):** `uv run python steps/try5_retry_storm.py` and `steps/try5_retry_storm_sdk.py`. The same request gets the same 400 every time; four attempts take seconds instead of a fraction of one. Retrying a bad request costs time and hides the bug. Nothing to keep: the code is not changed.
- **Next problem:** we can't wait for a real outage to test failure handling, and a run must always end.

## Chapter 6 · Failures on purpose, and hard limits
- **Problem:** untested failure handling, and runs with no ceiling.
- **Build:** `tools_2_failure_injector.py`: `AUTODOCS_FAIL_TOOL_CALLS` (`every`, or call numbers such as `2,3`) fails chosen tool calls without running them. `agent_2_limits.py`: `Limits` (steps, token budget, seconds), a budget line in every turn, a give-up after 4 rounds in which every tool failed (a nudge at 2), and model errors caught in the loop (`model error: <type>`, run record still written). `cli_2_cli_limits.py`: the command line passes the limits and the switch.
- **Run (free):** `uv run python steps/try6_injector.py`.
- **Run (with key, about $0.01):**
  ```bash
  AUTODOCS_FAIL_TOOL_CALLS=1     uv run python -m autodocs_project feat/coupon-stacking
  AUTODOCS_FAIL_TOOL_CALLS=every uv run python -m autodocs_project feat/coupon-stacking
  uv run python -m autodocs_project feat/review-moderation --budget-tokens 5000
  ```
  With `=1` the run recovers. With `every` it ends "done" but its summary was written from the branch name alone: read the **coverage** column of the report, not the summary. With a 5,000-token budget the model does not finish early: the hard stop does.
- **Then:** `uv run python -m autodocs_project.report runs` prints the cost table.

## The finished code

| Step file | Equals | Chapter |
|---|---|---|
| `repo_tools_1_parse_notes.py` | `src/autodocs_project/repo_tools.py` | 3 |
| `writeup_1_facts.py` | `writeup.py` | 3 |
| `config_1_settings.py` | `config.py` | 4 |
| `llm_1_typed_errors.py` | `llm.py` | 4 |
| `tools_2_failure_injector.py` | `tools.py` | 6 |
| `agent_2_limits.py` | `agent.py` | 6 |
| `cli_2_cli_limits.py` | `cli.py` | 6 |

`cli_1_check_inputs.py`, `tools_1_errors_as_data.py` and `agent_1_tool_errors.py` are earlier
points of `cli.py`, `tools.py` and `agent.py`; `cli_2_cli_limits.py`, `tools_2_failure_injector.py` and `agent_2_limits.py` are the finished ones. `bash steps/check_steps.sh` checks the table and that every
file compiles; `out_try*.txt` are the recorded outputs of the free demos.

## Which files each chapter uses

| Chapter | Step files (build) | Demo scripts (run) | Recorded outputs | Package files it changes |
|---|---|---|---|---|
| 0 · Starting point | `session3_final/` (7 files, read only) | none | none | none |
| 1 · Check before spending | `cli_1_check_inputs.py` | `try1_check_inputs.py` | `out_try1_check_inputs.txt` | `cli.py` |
| 2 · Errors are data | `tools_1_errors_as_data.py`, `agent_1_tool_errors.py` | `try2_errors_as_data.py` | `out_try2_errors_as_data.txt` | `tools.py`, `agent.py` |
| 3 · Facts beat guesses | `repo_tools_1_parse_notes.py`, `writeup_1_facts.py` | `try3_warm_up.py`, `try3_corrections.py` | `out_try3_warm_up.txt`, `out_try3_corrections.txt` | `repo_tools.py`, `writeup.py` |
| 4 · Typed errors and retries | `config_1_settings.py`, `llm_1_typed_errors.py` | `try4_classify_429.py` | `out_try4_classify_429.txt` | `config.py`, `llm.py` |
| 5 · Retrying a 400 | none (nothing is kept) | `try5_retry_storm.py`, `try5_retry_storm_sdk.py` | none (needs your key) | none |
| 6 · Failures on purpose, limits | `tools_2_failure_injector.py`, `agent_2_limits.py`, `cli_2_cli_limits.py` | `try6_injector.py` | `out_try6_injector.txt` | `tools.py`, `agent.py`, `cli.py`; `report.py` prints the cost table |

## Files left over

Every file in `steps/` is used by a chapter except these two, which support the whole folder:

| File | What it is |
|---|---|
| `README.md` | This storyline |
| `check_steps.sh` | Checks that the finished step files equal the package and that every file compiles |

Outside `steps/`, these files are not tied to one chapter:

| File | Why |
|---|---|
| `src/autodocs_project/__init__.py`, `__main__.py` | The entry points, unchanged since Session 3 |
| `tests/` | The 53 tests for the finished package (not run by any chapter; `uv run pytest -q`) |
| `docs/stop-condition.md`, `docs/tool-standard.md` | Updated for Session 4: limits and failures as data |
| `reports/slot1-report.md` | The cost report; the S4 section waits for your real runs |
| `commands.md`, `README.md`, `pyproject.toml`, `requirements.txt` | Project notes and setup |

## Six rules to remember
1. Check everything free before the first model call.
2. Errors are data: nothing escapes a tool.
3. Code overrides the model only with facts it can check, and records each override.
4. Retry only 408 and 5xx, with a timeout and a maximum number of attempts; never 400.
5. Tell a per-minute 429 (wait) from a daily quota (stop).
6. Every run has hard limits: steps, tokens, time, failed rounds.
