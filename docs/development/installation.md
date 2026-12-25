# Installation Guide

## Prerequisites

- Python 3.12
- uv
- Node.js 22+
- npm
- Docker Desktop
- Git

## Environment

Copy .env.example to .env.

Configure the PostgreSQL password.

## Python

From repository root:

    uv sync --all-packages

Run tests:

    uv run pytest

Run backend:

    uv run --package agent-platform-backend uvicorn agent_platform.main:app --reload --app-dir backend/src

## Frontend

    cd frontend
    npm install
    npm run dev

## Docker

From repository root:

    docker compose up --build -d

## Stop

    docker compose down

## Reset local database

WARNING: This deletes local database data.

    docker compose down -v
