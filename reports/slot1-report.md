# Slot 1 report: AutoDocs

One row per run worth keeping. Every number comes from a real run.

| Session | Goal | Model | Steps | Input tokens | Output tokens | Cost (USD) | Stop | Notes |
|---|---|---|---|---|---|---|---|---|
| S1 | List the functions `feat/coupon-stacking` adds (diff attached) | gemini-3.5-flash-lite | 1 | 2,485 | 14 | 0.00078 | done | The counting call said 2,449; the extra 36 is the system prompt |
| S2 | Line counts for `app/*` and `data/sample.csv` (practice tools) | gemini-3.5-flash-lite | 3 | 876 | 121 | 0.00057 | done | Tools offered: count_lines, list_directory; one to two calls per turn, all results in one message |
| S2 | Line counts for `app/main.py` and `app/utils.py`, both results sent back (control) | gemini-3.5-flash-lite | 2 | 502 | 65 | 0.00031 | done | Baseline for the lost-result demo |
| S2 | The same two counts with one result dropped (planted failure) | gemini-3.5-flash-lite | 3 | 792 | 84 | 0.00045 | done | No error; the model re-asked for the lost result: one extra step, 45% more cost than the control |
