# agent-platform

Enterprise Agent Platform.

## MVP1

Create reusable agents declaratively, govern their permissions,
consume them through VS Code, and inspect execution traces
through the administration portal.

## Technology

- Python 3.12
- uv
- FastAPI
- React
- TypeScript
- Vite
- PostgreSQL
- SQLAlchemy
- Docker Compose

## Development

    uv sync --all-packages

    uv run pytest

    docker compose up --build -d

## Services

- Portal: http://localhost:5173
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- PostgreSQL: localhost:5432
