"""AutoDocs front end: upload a git bundle, pick a branch, get the PR write-up and docstrings.

Run it from the project folder:  uv run streamlit run streamlit_app.py

What happens, in order (each step is a chapter of steps/session6/README.md):
1. The bundle is saved and turned into a LOCAL COPY of the repository (intake.py).
2. AutoDocs runs on a clone of that copy, so neither the upload nor the copy is ever edited.
3. The docstrings are shown as SUGGESTIONS: path, function, status and text. Nothing is applied.
"""

import argparse
import hashlib
import json
from pathlib import Path

import streamlit as st

from autodocs_project.cli import InputError, run_and_record, validate
from autodocs_project.config import (
    API_KEY,
    LANGFUSE_KEYS_SET,
    MODEL_NAME,
    PRICES_USD_PER_MILLION,
    REPOS_DIR,
    RUNS_DIR,
    UPLOADS_DIR,
    WORK_ROOT,
)
from autodocs_project.intake import (
    IntakeError,
    default_base,
    fingerprint,
    import_bundle,
    list_branches,
)

STATUS_HELP = {
    "missing": "still has no docstring (the agent did not write one)",
    "added": "had no docstring on the branch; the agent wrote one",
    "updated": "had a docstring that the agent changed; the old text is shown",
    "unchanged": "already had a good docstring; left as it was",
}

st.set_page_config(page_title="AutoDocs", page_icon="📝", layout="wide")
st.title("AutoDocs")
st.caption("Upload a git bundle of any repository. AutoDocs reads one branch and writes its pull "
           "request description, release note and docstring suggestions.")

# ---- Sidebar: key, models, limits -------------------------------------------------------------
with st.sidebar:
    st.header("Settings")
    key_input = st.text_input("Gemini API key", type="password", value="",
                              placeholder="uses GEMINI_API_KEY from .env if empty",
                              help="Used for this session only; never written to disk or logged.")
    api_key = key_input.strip() or API_KEY
    models = sorted(PRICES_USD_PER_MILLION)
    model = st.selectbox("Model (reads, calls tools)", models, index=models.index(MODEL_NAME))
    writer = st.selectbox("Writer model (final answer only)", ["same as above", *models],
                          help="A stronger writer cost 3x or more in Session 6's measurements.")
    engine = st.radio("Engine", ["hand", "langchain"], horizontal=True,
                      help="The hand-written loop enforces every limit; LangChain only the step cap.")
    max_steps = st.number_input("Max steps", 1, 30, 12)
    budget = st.number_input("Token budget", 1_000, 200_000, 60_000, step=5_000)
    seconds = st.number_input("Time limit (s)", 10, 900, 300, step=30)
    st.caption(f"Langfuse tracing: {'ON' if LANGFUSE_KEYS_SET else 'off (no keys in .env)'}")

# ---- Step 1: the bundle becomes a local copy --------------------------------------------------
st.subheader("1 · Upload a bundle")
st.code("git bundle create my-repo.bundle --all     # run inside your repository", language="bash")
upload = st.file_uploader("A .bundle file", type=["bundle"])
if upload is None:
    st.info("Make a bundle with the command above, then drop it here.")
    st.stop()

data = upload.getvalue()
digest = hashlib.sha256(data).hexdigest()[:8]
if st.session_state.get("bundle_digest") != digest:
    saved = UPLOADS_DIR / digest / Path(upload.name).name  # one folder per upload
    saved.parent.mkdir(parents=True, exist_ok=True)
    saved.write_bytes(data)
    try:
        copy = import_bundle(saved, REPOS_DIR)
    except IntakeError as exc:
        st.error(f"This bundle cannot be used: {exc}")
        st.stop()
    st.session_state.update(bundle_digest=digest, copy=str(copy), results=None)

copy = Path(st.session_state["copy"])
branches = list_branches(copy)
st.success(f"Local copy ready: `{copy}`  ·  {len(branches)} branch(es)")

# ---- Step 2: pick a branch and run ------------------------------------------------------------
st.subheader("2 · Pick the branch to document")
base = default_base(branches)
left, right = st.columns(2)
others = [b for b in branches if b != base] or branches
branch = left.selectbox("Branch to document", others)
base = right.selectbox("Compare against", branches, index=branches.index(base))

if st.button("Run AutoDocs", type="primary"):
    before = fingerprint(copy)
    args = argparse.Namespace(
        repo=str(copy), branch=branch, base=base, engine=engine, max_steps=int(max_steps),
        budget_tokens=int(budget), max_seconds=float(seconds),
        writer_model=None if writer == "same as above" else writer, out=str(RUNS_DIR / "app"))
    try:
        validate(args, api_key, model)
    except InputError as exc:
        st.error(f"Not started: {exc}")
        st.stop()
    lines: list[str] = []
    live = st.empty()

    def log(line: str) -> None:
        """Show each trace line as it happens."""
        lines.append(line)
        live.code("\n".join(lines[-14:]))

    with st.spinner("AutoDocs is reading the branch..."):
        record = run_and_record(args, api_key, model, log=log,
                                work_dir=WORK_ROOT / "app" / digest)
    st.session_state["results"] = (record, fingerprint(copy) == before)

# ---- Step 3: results --------------------------------------------------------------------------
results = st.session_state.get("results")
if results:
    record, untouched = results
    st.subheader("3 · Results")
    a, b, c, d = st.columns(4)
    a.metric("Stop", record["stop_reason"][:28])
    b.metric("Steps / tool calls", f"{record['steps']} / {record['tool_calls']}")
    c.metric("Cost (USD)", f"${record['cost_usd']:.5f}")
    d.metric("Duration", f"{record['duration_s']} s")
    if untouched:
        st.caption("Your local copy was not changed by this run (checked: branches and files).")
    pr_tab, doc_tab, cost_tab, raw_tab = st.tabs(
        ["PR + release note", "Docstrings (suggestions)", "Cost and trace", "Run record"])

    with pr_tab:
        if record["markdown"]:
            st.markdown(record["markdown"])
        else:
            st.warning(f"No write-up: {record['stop_reason']}. The trace shows where it stopped.")

    with doc_tab:
        st.caption("Suggestions only. AutoDocs wrote these in its own clone; nothing was applied "
                   "to your repository. Copy what you want.")
        rows = []
        for key, info in record["docstrings"].items():
            path, function = key.split("::", 1)
            rows.append({"Path": path, "Function": function, "Status": info["status"],
                         "Docstring": info["docstring"] or "(none)",
                         "Previous": info.get("previous") or ""})
        if rows:
            st.table(rows)
            with st.expander("What the statuses mean"):
                for status, meaning in STATUS_HELP.items():
                    st.markdown(f"- **{status}**: {meaning}")
        else:
            st.info("The branch changes no application functions.")
        if record["docstring_patch"]:
            st.markdown("**The same suggestions as a diff**")
            st.code(record["docstring_patch"], language="diff")

    with cost_tab:
        st.table([{"Model": name, "Input": u["input_tokens"], "Cached": u["cached_tokens"],
                   "Output": u["output_tokens"], "Thinking": u["thinking_tokens"]}
                  for name, u in record["usage_by_model"].items()])
        st.code("\n".join(record["trace"]))

    with raw_tab:
        st.json(record, expanded=False)
        st.download_button("Download the run record (.json)",
                           data=json.dumps(record, indent=2),
                           file_name=f"{record['branch'].replace('/', '_')}.json")

