# AutoDocs on Cloud Run: the Streamlit app, built from source by Cloud Build.
# Each visitor pastes their own Gemini key in the sidebar; no key is stored in the image.
FROM python:3.12-slim

# git is how bundles become local copies and how every run clones its workspace.
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.13.8 /uv /bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_HTTP_TIMEOUT=120

# Dependencies first, so a code change does not download them again.
COPY pyproject.toml uv.lock README.md ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev --no-install-project
COPY src ./src
COPY streamlit_app.py ./
COPY .streamlit ./.streamlit
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev

# Cloud Run only lets /tmp be written to; git refuses repos owned by another user.
RUN useradd --create-home autodocs
USER autodocs
ENV PATH="/app/.venv/bin:$PATH" PORT=8080 AUTODOCS_WORK_DIR=/tmp/autodocs
EXPOSE 8080
CMD ["sh", "-c", "exec streamlit run streamlit_app.py --server.port=${PORT} --server.address=0.0.0.0"]
