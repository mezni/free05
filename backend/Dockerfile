FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./
COPY backend/pyproject.toml backend/pyproject.toml
COPY backend/src backend/src

RUN uv sync --frozen --no-dev --package agent-platform-backend

EXPOSE 8000

CMD ["uv", "run", "--no-sync", "--package", "agent-platform-backend", "uvicorn", "agent_platform.main:app", "--host", "0.0.0.0", "--port", "8000"]
