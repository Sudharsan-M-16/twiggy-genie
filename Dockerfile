FROM node:24-slim AS ui
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend ./
RUN npm run lint && npm run build

FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.17 /uv /usr/local/bin/uv
WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
ENV PATH="/srv/.venv/bin:$PATH" PYTHONPATH=/srv/backend
COPY backend backend
COPY alembic.ini .
COPY data/synthetic data/synthetic
COPY --from=ui /web/dist frontend/dist
USER 10001
CMD ["sh","-c","exec uvicorn twiggy.app:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]
