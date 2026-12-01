# AutoDocs

An agent that documents a finished branch of a Python repository: it reads the diff, opens the files it
needs, suggests docstrings for functions that are missing or wrong ones, and writes a pull request
description and release note. Built session by session; this is the state at the end of Session 6
(a complete bill, traces, a model per step, bundles as input, a Streamlit app and a Cloud Run deploy).

```bash
uv sync
cp .env.example .env                       # put GEMINI_API_KEY=... in it
uv run streamlit run streamlit_app.py      # upload a git bundle, pick a branch, run AutoDocs
uv run python -m autodocs_project feat/coupon-stacking     # or the command line, on shoplite/
```

Make a bundle of any repository with `git bundle create my-repo.bundle --all`. AutoDocs makes a local
copy first, runs on a clone of that copy, and shows its docstring edits as suggestions: your repository
is never changed.

- `src/autodocs_project/` the finished code. Settings (models, prices, folders) are in `config.py`.
- `streamlit_app.py` the front end (project root, outside the package and the steps).
- `steps/` the build, in order: `steps/README.md` is the Session 6 storyline, with its free demos.
- `Session_06_AutoDocs_Traces_Bill_and_Shipping_v2.docx` the Session 6 learner document, with screenshots (pictures in `screenshots/`).
- `commands.md` every command, including the Cloud Run deploy. `Dockerfile` builds the app for Cloud Run.
- `docs/` the stop condition and the tool standard. `reports/` the cost report. `runs/` run records.
- `.gitleaks.toml` and `.pre-commit-config.yaml` block committed keys.
