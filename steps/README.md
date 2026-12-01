# Session 6 storyline: see inside a run, pay for it knowingly, and ship it

Session 5 left AutoDocs working, surviving failures and compared with a framework. Before anyone else
uses it, four things are missing: we cannot see inside a run, we cannot say exactly what it cost, it
only documents a repository sitting on our own disk, and it has no front door. Today we fix all four,
keep the keys safe, and put it on a public link.

The question for the day: **can someone who did not watch the run tell what happened, what it cost
and whether to trust it?**

Run every command from the project folder (`~/Desktop/autodocs_project`). The finished code is in
`src/autodocs_project/`; the front end is `streamlit_app.py` in the project root. The `try_*` files here
are small demos, each with its recorded `out_*.txt`. Settings (models, prices, folders) live in
`src/autodocs_project/config.py`. `bash steps/check_steps.sh` checks that everything compiles
and the free demos still print what is recorded.

## Chapter 0 · The starting point (Session 5, kept as it was)
- **State:** the hand loop and the LangChain engine, a contract (`writeup.py`), typed errors, hard limits,
  run records and a report.
- **Changed today:** `llm.py`, `agent.py`, `cli.py`, `config.py`, `langchain_agent.py`, `report.py`,
  `compare.py`. **New today:** `tracing.py`, `intake.py`, `streamlit_app.py`, a `Dockerfile`.

## Chapter 1 · The bill says one thing, the trace another
- **Problem:** a run on `feat/review-moderation` (cheap reader, stronger writer) stopped with "output cap
  reached". Its run record says **$0.02199**. Its trace in Langfuse adds up to **$0.00308**, and shows only
  the cheap model.
- **Task (2 min, chat):** where did the other 85% go?
- **Finding:** the writer was called outside the code that records model calls, so the trace missed the
  most expensive step. After the fix the trace adds up to $0.02268 and explains the failure: the writer
  made 4,080 output tokens against a cap of 4,096, but only 152 were text; the rest was thinking.
- **Next problem:** the bill cannot even tell text from thinking. Fix the bill first.

## Chapter 2 · The bill in code
- **Idea:** four kinds of token. Fresh input, cached input (about a tenth of the price), output, and
  thinking (billed as output and counted toward the output cap).
- **Code:** `Usage` keeps `thinking_tokens` and `cached_tokens` apart; `cost_usd` prices each kind;
  `config.py` has a `cached` price for every model.
- **Run (free):** `uv run python steps/try_bill.py` (`out_try_bill.txt`). The writer's call:
  4,830 in and 4,080 out on `gemini-3.6-flash` = **$0.01892**. Without its thinking it would be $0.00419.
- **Poll:** price that call by hand first (4,830 × $0.75 / 1M + 4,080 × $3.75 / 1M).
- **Next problem:** a correct bill still does not show *which step* spent it.

## Chapter 3 · The tracer
- **Idea:** a trace is a receipt. The run is a **span**; each model call is a **generation** (model, usage,
  cost); each tool call is an **entry** with its input and result.
- **Code:** `tracing.py`, a small `Tracer` class. With no Langfuse keys in `.env` it does nothing, so a run
  never depends on an account. `flush()` sends everything before a short command exits.
- **Run (free):** `uv run python steps/try_tracer_off.py`: `tracing on: False`, and the run still
  finishes.
- **Ask:** a 5-second run forgets `flush()`: what do you see in Langfuse? (Often nothing: the SDK sends in
  the background and the process ended first.)
- **Next problem:** the tracer exists, but the opening bug was one model call made outside it.

## Chapter 4 · Every model call through one traced helper
- **Code:** in `agent.py`, `ask()` makes every model call inside `tracer.model_call`, the writer's
  included; `for_trace()` keeps a short copy of the conversation (1,500 characters a message).
- **Read before you ship:** is a key or a whole diff ever sent to Langfuse? No: `for_trace` caps messages
  and keys are never in messages. **Vote:** a coding assistant offers to "log the whole diff and every file
  for completeness". Reject: traces explain a run, they are not a copy of the repository.
- **Check:** the traced total must equal `cost_usd` in the run record.
- **Next problem:** with a correct bill and a complete trace, we can finally measure a design choice.

## Chapter 5 · A model per step, measured
- **Idea:** a cheap model reads and calls tools; a stronger one writes the final answer
  (`--writer-model gemini-3.6-flash`). Sounds better. Do the numbers agree?
- **Run (needs the paid key, about $0.04 for all six):**
  ```bash
  uv run python -m autodocs_project feat/coupon-stacking --out runs/my-reader
  uv run python -m autodocs_project feat/coupon-stacking --writer-model gemini-3.6-flash --out runs/my-split
  ```
  Recorded results are in `runs/s6-reader/` and `runs/s6-split/`; the table is in `reports/slot1-report.md`.
- **Finding:** the reader alone covered 15 of 15 functions for a third of the cost or less; the split cost
  3× to 5.7×, and on `feat/review-moderation` the writer's thinking hit the output cap (0/7 covered).
  **Decision: the reader alone stays the default.** A higher cap or a thinking budget could change that:
  measure before you decide.
- **Next problem:** every run so far used a repository already on this disk. Real users have only a file.

## Chapter 6 · Local copy first
- **Idea:** a **git bundle** is a repository in one file (`git bundle create my.bundle --all`). Before any
  run, AutoDocs turns the upload into a local copy with every branch as a local branch. The run then clones
  that copy once more, so the upload and the copy are never edited.
- **Code:** `intake.py` (`import_bundle`, `list_branches`, `default_base`, `fingerprint`); `--bundle` on the
  command line.
- **Run (free):** `uv run python steps/try_bundle_intake.py`
- **Next problem:** the agent edits docstrings in its clone. Where does that work go?

## Chapter 7 · PR and docstrings as a suggestion
- **Idea:** the edits in the run's own clone are not changes to your repository. They are shown as
  suggestions: exact path, function, status (**missing**, **added**, **updated**, **unchanged**), the new
  docstring and, for an update, the old one, plus the same thing as a diff. Nothing is ever applied.
- **Code:** `docstring_status()` and `docstring_patch()` in `repo_tools.py` (kept from Session 5); both are
  saved in every run record.
- **Run (free, no model; we play the agent):** `uv run python steps/try_docstring_suggestions.py`
  ends with `your local copy unchanged: True`.
- **Next problem:** a person needs a page, not a JSON file.

## Chapter 8 · The Streamlit app
- **Code:** `streamlit_app.py` in the project root (outside `src/` and outside `steps/`). Upload a bundle →
  local copy → pick a branch → run → tabs: PR + release note, Docstrings (suggestions), Cost and trace,
  Run record. The visitor's key lives in that session only.
- **Run:** `uv run streamlit run streamlit_app.py`, open http://localhost:8501.
- **Ask:** a visitor pastes their key and starts a run. Where does the key go, and where is it stored?
  (Into one session's memory, passed to the model client; never written to disk or logged.)
- **Next problem:** a public page and a public repository both make one slip expensive: a pasted key.

## Chapter 9 · Keeping keys safe
- **Idea:** keys live in `.env`, which git ignores. A key pasted into a settings file is one commit from a
  public repository. `pre-commit` runs **gitleaks** on what you are about to commit; the project adds one
  rule (`.gitleaks.toml`) for Google AI Studio's new `AQ.` keys, which gitleaks 8.30.1 does not know.
- **Run (free, in a throwaway repo, with a fake random key):** `bash steps/try_key_check.sh`
  (recorded in `out_try_key_check.txt`): the key commit **fails** with the value redacted, the notes
  commit **passes**. A fake key of repeated letters would get through: a scanner is a safety net.
- **Turn it on once per clone:** `uv run pre-commit install`.
- **Poll:** the key was pushed an hour ago; is deleting it in a new commit enough? **No:** history, forks
  and caches keep it. Rotate: make a new key in AI Studio, update `.env`, delete the old one.

## Chapter 10 · An unseen repository, the report and the ship
- **Run:** upload a bundle of a repository AutoDocs has never seen, and document one branch. Recorded
  examples: `feat/gift-cards` (11 of 12 covered, missed `Order.to_dict`) and `feat/shipping-zones`
  (2 of 2, and it corrected a stale docstring). A miss and a catch on the same day is the honest picture.
- **Report:** `uv run python -m autodocs_project.report runs/app` (or any run folder); the S6 section of
  `reports/slot1-report.md` has the model split, the unseen branches and the secret scan.
- **Ship (Cloud Run, built from the `Dockerfile`):** the exact commands are in `commands.md`
  ("Deploy to Cloud Run").
- **Last question:** in one sentence for a hiring manager, what does AutoDocs do, and what number proves it?
  (For example: documents a branch for under a cent, and the trace adds up to the bill.)

## What each chapter touches

| Chapter | Files | Free to run |
|---|---|---|
| 1 · Bill vs trace | `reports/slot1-report.md` | reading only |
| 2 · The bill | `llm.py`, `config.py` | `try_bill.py` |
| 3 · The tracer | `tracing.py` | `try_tracer_off.py` |
| 4 · One traced helper | `agent.py` | the output-cap stop is in `docs/stop-condition.md` |
| 5 · A model per step | `agent.py`, `cli.py` | recorded runs in `runs/s6-*` |
| 6 · Local copy first | `intake.py`, `cli.py` | `try_bundle_intake.py` |
| 7 · Docstring suggestions | `repo_tools.py` | `try_docstring_suggestions.py` |
| 8 · The app | `streamlit_app.py`, `.streamlit/` | `uv run streamlit run streamlit_app.py` |
| 9 · Keys | `.gitleaks.toml`, `.pre-commit-config.yaml` | `try_key_check.sh` |
| 10 · Ship | `Dockerfile`, `.dockerignore` | needs a Google Cloud project |
