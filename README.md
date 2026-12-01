# AutoDocs

An agent that documents a finished branch of a Python repository: it reads the diff, opens the files
it needs, fixes missing or wrong docstrings, and writes a pull request description and release note.
Built session by session; this is the state at the end of Session 4 (handling failures).

```bash
uv sync
cp .env.example .env            # or create .env with GEMINI_API_KEY=...
uv run pytest -q                # no key, no cost
uv run python -m autodocs_project feat/coupon-stacking     # needs the key; documents shoplite/
```

- `src/autodocs_project/` the finished code. Settings are in `config.py`.
- `steps/` the build, in order, with the storyline: start at `steps/README.md`.
- `docs/` the stop condition and the tool standard. `reports/` the cost report. `runs/` run records.
