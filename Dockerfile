FROM python:3.14-slim-bookworm
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv

ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1
WORKDIR /app

# Dependencies first: this layer is only rebuilt when these two files change
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

# Then the code
COPY README.md ./
COPY src ./src
RUN uv sync --locked --no-dev

RUN useradd --create-home app
USER app
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000
CMD ["fastapi", "run", "src/ledger/api.py", "--host", "0.0.0.0", "--port", "8000"]
