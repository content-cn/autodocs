"""AutoDocs on a web page: upload a git bundle, pick a branch, read the results."""

import argparse
import hashlib
import sys
from pathlib import Path

import streamlit as st

# The AutoDocs files import each other by plain name, so we add their folder.
sys.path.insert(0, str(Path(__file__).parent / "src" / "autodocs_project"))

from cli import InputError, run_and_record, validate
from config import API_KEY, MODEL_NAME, PRICES_USD_PER_MILLION
from config import REPOS_DIR, RUNS_DIR, UPLOADS_DIR
from intake import IntakeError, import_bundle, list_branches, state_of

st.set_page_config(page_title="AutoDocs", layout="wide")
st.title("AutoDocs")
st.caption("Upload a git bundle. AutoDocs reads one branch and suggests its "
           "pull request description and docstrings.")

# The settings on the left.
with st.sidebar:
    st.header("Settings")
    typed = st.text_input("Gemini API key", type="password",
                          placeholder="empty = the key in .env")
    api_key = typed.strip() or API_KEY
    models = ["same model", *sorted(PRICES_USD_PER_MILLION)]
    writer = st.selectbox("Writer model (final answer)", models)
    engine = st.radio("Engine", ["hand", "langchain"], horizontal=True)
    max_steps = st.number_input("Max steps", 1, 30, 12)
    budget = st.number_input("Token budget", 1_000, 200_000, 60_000, step=5_000)

# Step 1: the upload becomes a local copy.
st.subheader("1 · Upload a bundle")
upload = st.file_uploader("A .bundle file", type=["bundle"])
if upload is None:
    st.info("Make one with: git bundle create my-repo.bundle --all")
    st.stop()
data = upload.getvalue()
digest = hashlib.sha256(data).hexdigest()[:8]
saved = UPLOADS_DIR / digest / Path(upload.name).name
if st.session_state.get("digest") != digest:
    saved.parent.mkdir(parents=True, exist_ok=True)
    saved.write_bytes(data)
    try:
        copy = import_bundle(saved, REPOS_DIR)
    except IntakeError as exc:
        st.error(f"This bundle cannot be used: {exc}")
        st.stop()
    st.session_state.update(digest=digest, copy=str(copy), result=None)
copy = Path(st.session_state["copy"])
branches = list_branches(copy)
st.success(f"Local copy ready: {len(branches)} branches")

# Step 2: choose a branch and run.
st.subheader("2 · Pick the branch to document")
base = "main" if "main" in branches else branches[0]
branch = st.selectbox("Branch", [b for b in branches if b != base])
if st.button("Run AutoDocs", type="primary"):
    args = argparse.Namespace(
        repo=str(copy), branch=branch, base=base, engine=engine,
        max_steps=int(max_steps), budget_tokens=int(budget), max_seconds=300.0,
        writer_model=None if writer == "same model" else writer,
        out=str(RUNS_DIR / "app"))
    try:
        validate(args, api_key, MODEL_NAME)
    except InputError as exc:
        st.error(f"Not started: {exc}")
        st.stop()
    lines: list[str] = []
    live = st.empty()

    def log(line: str) -> None:
        """Show each trace line as it happens."""
        lines.append(line)
        live.code("\n".join(lines))

    before = state_of(copy)
    with st.spinner("AutoDocs is reading the branch..."):
        record = run_and_record(args, api_key, log=log)
    live.empty()
    st.session_state["result"] = (record, state_of(copy) == before)

# Step 3: the results.
if st.session_state.get("result"):
    record, untouched = st.session_state["result"]
    st.subheader("3 · Results")
    a, b, c = st.columns(3)
    a.metric("Stop", record["stop_reason"])
    b.metric("Steps / tool calls", f"{record['steps']} / {record['tool_calls']}")
    c.metric("Cost (USD)", f"{record['cost_usd']:.5f}")
    if untouched:
        st.caption("Checked: your local copy was not changed by this run.")
    text_tab, doc_tab, cost_tab = st.tabs(
        ["PR + release note", "Docstrings (suggestions)", "Cost and trace"])
    with text_tab:
        st.markdown(record["markdown"] or f"No write-up: {record['stop_reason']}")
    with doc_tab:
        st.caption("Suggestions only. Nothing was applied to your repository.")
        st.table([{"function": key, "status": info["status"],
                   "docstring": info["docstring"] or "(none)"}
                  for key, info in record["docstrings"].items()])
        st.code(record["docstring_patch"] or "(no edits)", language="diff")
    with cost_tab:
        st.table([{"model": name, **used}
                  for name, used in record["usage_by_model"].items()])
        st.code("\n".join(record["trace"]))
