# AutoDocs on Cloud Run: the web page, built from this folder.
# No key is stored in the image.
FROM python:3.12-slim

# git makes the local copies and the workspace of each run.
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /bin/uv
WORKDIR /app

# The libraries first, so a code change does not download them again.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
COPY streamlit_app.py ./
COPY .streamlit ./.streamlit
RUN uv sync --frozen --no-dev

# Run as a normal user; only /tmp needs to be writable for the work.
RUN useradd --create-home autodocs && chown -R autodocs /app
USER autodocs
ENV PATH="/app/.venv/bin:$PATH" PORT=8080 AUTODOCS_WORK_DIR=/tmp/autodocs
EXPOSE 8080
CMD ["sh", "-c", "exec streamlit run streamlit_app.py --server.port=${PORT} --server.address=0.0.0.0"]
