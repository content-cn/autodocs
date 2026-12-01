# AutoDocs

An agent that documents a finished branch of a Python repository: it reads the diff, opens the files
it needs, fixes missing or wrong docstrings, and writes a pull request description and release note.
Built session by session; this is the state at the end of Session 5 (the same agent on LangChain,
compared with the hand-written loop).

```bash
uv sync
cp .env.example .env            # or create .env with GEMINI_API_KEY=...
uv run python -m autodocs_project feat/coupon-stacking                      # hand loop (default); needs the key
uv run python -m autodocs_project feat/coupon-stacking --engine langchain  # the same agent on LangChain
```

- `src/autodocs_project/` the finished code. Settings are in `config.py`.
- `steps/` the build, in order, with the storyline: start at `steps/README.md`.
- `docs/` the stop condition and the tool standard. `reports/` the cost report (`s5-hand/` and `s5-langchain/` hold the Session 5 run records). `runs/` run records.
