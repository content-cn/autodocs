# Slot 1 report: AutoDocs

One row per run worth keeping. Every number comes from a real run.

| Session | Goal | Model | Steps | Input tokens | Output tokens | Cost (USD) | Stop | Notes |
|---|---|---|---|---|---|---|---|---|
| S1 | List the functions `feat/coupon-stacking` adds (diff attached) | gemini-3.5-flash-lite | 1 | 2,485 | 14 | 0.00078 | done | The counting call said 2,449; the extra 36 is the system prompt |
| S2 | Line counts for `app/*` and `data/sample.csv` (practice tools) | gemini-3.5-flash-lite | 3 | 876 | 121 | 0.00057 | done | Tools offered: count_lines, list_directory; one to two calls per turn, all results in one message |
| S2 | Line counts for `app/main.py` and `app/utils.py`, both results sent back (control) | gemini-3.5-flash-lite | 2 | 502 | 65 | 0.00031 | done | Baseline for the lost-result demo |
| S2 | The same two counts with one result dropped (planted failure) | gemini-3.5-flash-lite | 3 | 792 | 84 | 0.00045 | done | No error; the model re-asked for the lost result: one extra step, 45% more cost than the control |

## S3: v1, the contract (gemini-3.5-flash-lite, 2026-11-25)

Three class branches, run with `uv run python -m autodocs_project <branch>`; the table is copied from the run records in `runs/` (coverage compares each write-up with the `changed` list in its record; the docstring column counts the entries of its `docstrings` map). Every number comes from those records. `feat/coupon-stacking` was run on the instructor's local copy, which has one extra commit in `shoplite/services/coupons.py` (see the Instructor Note in the session document): it has 8 changed functions, not the 4 of the class branch.

| Branch | Model | Stop | Steps | Tool calls | Input tokens | Output tokens | Cost (USD) | Changed functions covered | Docstrings added / updated / missing | Could not determine |
|---|---|---|---|---|---|---|---|---|---|---|
| `feat/coupon-stacking` | gemini-3.5-flash-lite | done | 2 | 1 | 4,141 | 866 | 0.00341 | 8/8 | 0 / 0 / 2 | 0 |
| `feat/review-moderation` | gemini-3.5-flash-lite | done | 3 | 2 | 11,285 | 800 | 0.00539 | 7/7 | 0 / 0 / 0 | 0 |
| `fix/stock-race` | gemini-3.5-flash-lite | done | 2 | 1 | 3,676 | 533 | 0.00244 | 4/4 | 0 / 0 / 0 | 0 |

Total **$0.01124**; **19 of 19** changed functions covered.

Judgement on invented content, read against the code of each branch:

- `feat/coupon-stacking`: the eight functions match what the diff shows (the Rs 500 cap, the paid-only redemption count, the new code check and `coupons_in_cart` are all described correctly). The Changes list does not mention the `times_redeemed` change, though the function is covered. The docstring map shows `coupons_in_cart` and `remove_coupon` as `missing`: the agent made no `write_docstring` call in this run. `coupon_discount` is `unchanged` and its docstring does not mention the new cap.
- `feat/review-moderation`: the release note has the endpoint paths right (`POST /reviews/<id>/flag`, `GET /reviews/hidden`), but the Changes list says `POST /reviews/<id>/fn/flag`: the `fn/` is invented. `score_review_text` is marked `(empty)`.
- `fix/stock-race`: no row locks, `SELECT ... FOR UPDATE`, migration, retry loop or concurrency test is claimed; the write-up says the fix is one conditional UPDATE, as the code does. The agent edited no docstring in this run.

This is a single read by one person, not the faculty answer keys; check it against them before calling it final.

The planted failure from the session (`score_review_text`'s docstring deleted on `feat/review-moderation`, two runs each) was **not re-run here**. The numbers below are the recorded runs from the course material (`S03_..._AutoDocs_v1.zip`, `code/outputs/`):

| Contract | What the write-up said about `score_review_text` | Could not determine | Cost (USD) |
|---|---|---|---|
| No `body` field, run 1 | "Placeholder function for scoring review text using a moderation model." | Nothing | 0.00564 |
| No `body` field, run 2 | "Stub function for scoring review text with a moderation model." | Nothing | 0.00811 |
| `body` field, run 1 | `(empty)` with no description | Nothing | 0.00356 |
| `body` field, run 2 | `(empty)` "Placeholder function for scoring review text with a moderation model." | Nothing | 0.00364 |

Without the field, the only signal was a word in a sentence; with it, code can check `body == "empty"`. Step 11 (`breaks_1.py`) and step 12 (`writeup_2.py`) replay this without a model.

## S4: handling failures (gemini-3.5-flash-lite, 2026-11-26)

Four runs with the Session 4 code, from `runs/` (the table is the output of `autodocs_project.report`; each row is one record). Every number comes from those records. The Session 3 code (v1) was also run once on `chore/reports-refactor`: it called `low_stock` `implemented` and listed only the file path as undetermined (4 steps, $0.00368). A first v1 run hit a real 503 and crashed with a traceback and no record.

| Scenario | Stop | Steps | Tool calls (errors) | Input tokens | Output tokens | Cost (USD) | Covered | Could not determine | Corrected by code |
|---|---|---|---|---|---|---|---|---|---|
| `chore/reports-refactor`: the broken branch | done | 5 | 4 (0) | 11,057 | 579 | 0.00477 | 2/2 | 2 | 1 |
| `feat/coupon-stacking`, `AUTODOCS_FAIL_TOOL_CALLS=1` | done | 3 | 2 (1) | 4,504 | 565 | 0.00276 | 4/4 | 0 | 0 |
| `feat/coupon-stacking`, `AUTODOCS_FAIL_TOOL_CALLS=every` | done | 3 | 2 (2) | 2,110 | 133 | 0.00097 | 0/4 | 1 | 0 |
| `feat/review-moderation`, `--budget-tokens 5000` | token budget of 5,000 spent | 2 | 3 (0) | 5,828 | 84 | 0.00196 | 0/7 | - | 0 |

Total **$0.01046**. The `every` run ended "done", but its summary was written from the branch name alone: coverage 0/4 is what shows it. The 5,000-token run did not finish early on the budget advice; the hard stop ended it at step 2. A retried 400 took 8.9 s and 3 retries for nothing; without retries the same error came back in 0.13 to 0.56 s, and rejected requests were not billed (a good request straight after succeeded).

## S5: the same agent on two engines (gemini-3.5-flash-lite, 2026-11-27)

The hand loop and the LangChain engine on the three class branches, six live runs with the Session 5
code, from `runs/s5-hand/` and `runs/s5-langchain/`. Compare two records with
`python -m autodocs_project.compare a.json b.json`.

| Branch | Steps (hand / LC) | Tool calls | Cost (USD) | Covered |
|---|---|---|---|---|
| `feat/coupon-stacking` | 2 / 3 | 1 / 3 | 0.00248 / 0.00403 | 4/4 / 4/4 |
| `feat/review-moderation` | 2 / 2 | 1 / 1 | 0.00369 / 0.00361 | 7/7 / 7/7 |
| `fix/stock-race` | 2 / 2 | 1 / 1 | 0.00256 / 0.00250 | 4/4 / 4/4 |

Totals: **$0.00873** on the hand loop, **$0.01014** on LangChain; 15 of 15 functions covered by both. The
difference is how much each run chose to read (on `feat/coupon-stacking` the LangChain run opened both
changed files, the hand loop answered from the diff), not the framework's cost per call; the ratio moves
between recordings (1.6× to 2.4× so far). The LangChain engine applies only the step cap: no token budget,
time limit, give-up guard or failure switch. No run edited a docstring this time, so "Docstrings edited" is
0 in every row.

## S6: traces, the bill and a model per step (gemini-3.5-flash-lite, 2026-11-15)

Runs recorded with the Session 6 course build (the `s06-b` tag) and kept here as reference data:
`runs/s6-reader/`, `runs/s6-split/` and `runs/s6-unseen/`. They were not re-run from this folder:
regenerate any table with `uv run python -m autodocs_project.report runs/<folder>`; your own runs
(the CLI's `--out` folder, or the Streamlit app's `runs/app/`) go through the same command.

**One cheap model, or a cheap reader and a stronger writer (`gemini-3.6-flash`, `--writer-model`):**

| Branch | Reader only (USD) | Reader + writer (USD) | Covered (reader / split) |
|---|---|---|---|
| `feat/coupon-stacking` | 0.00257 | 0.01468 | 4/4 / 4/4 |
| `feat/review-moderation` | 0.00370 | 0.02199 | 7/7 / 0/7 |
| `fix/stock-race` | 0.00242 | 0.00723 | 4/4 / 4/4 |

Totals: **$0.00869** for the reader alone, 15 of 15 functions; the split cost 3× and 5.7× where it
worked. On `feat/review-moderation` the writer produced 4,080 output tokens against a cap of 4,096, but
only 152 were text: the rest was thinking, which counts toward the cap, so the run stopped with
"output cap reached" and no write-up. Decision: the reader alone stays the default.

**The trace has to add up to the bill.** The first build traced only the reader ($0.00308 of a
$0.02199 run). After every model call went through one traced helper, the same run's trace added up to
$0.02268 (the two calls priced at the rates in `config.py`).

**Two branches the agent had not seen** (`runs/s6-unseen/`):

| Branch | Steps | Cost (USD) | Covered | What happened |
|---|---|---|---|---|
| `feat/gift-cards` | 3 | 0.00893 | 11/12 | Missed `Order.to_dict` |
| `feat/shipping-zones` | 4 | 0.00488 | 2/2 | Rewrote a stale docstring ("same rate for every pincode") |

**Secret scan:** `pre-commit` runs gitleaks before each commit. In a throwaway repo a commit adding a
fake `AQ.` key was blocked (rule `google-ai-studio-auth-key`, value shown as REDACTED) and a notes-only
commit passed; recorded in `steps/out_try_key_check.txt`. A key of repeated letters has the
right shape but no randomness and goes through: a scanner is a safety net, not a guarantee.
