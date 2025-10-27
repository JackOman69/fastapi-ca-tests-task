ARG PYTHON_VERSION=3.13
FROM python:${PYTHON_VERSION}-slim AS base

RUN addgroup --system app && adduser --system --ingroup app --home /app app
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    UV_NO_SYNC=1 \
    UV_CACHE_DIR=/tmp/.cache/uv \
    PYTHONPATH=/app:$PYTHONPATH

RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

RUN mkdir -p /tmp/.cache/uv /app/.venv && chown -R app:app /tmp/.cache /app /app/.venv
USER app

COPY --chown=app:app pyproject.toml uv.lock ./

RUN uv sync --frozen --no-install-project --no-dev

COPY --chown=app:app . /app

RUN uv sync --frozen --no-dev

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8005