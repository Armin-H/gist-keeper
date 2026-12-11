# Gist Keeper

A personal app for quickly capturing what I learn, so I don't forget it.

## Requirements

- [uv](https://docs.astral.sh/uv/) (Python 3.14+)
- [Node.js](https://nodejs.org/) 26+ (includes npm)

## Setup

```sh
cp .env.example .env
uv sync --all-packages
cd frontend && npm install
```

## Run (development)

In two terminals:

```sh
uv run gist-api          # API on http://127.0.0.1:$API_PORT (default 8000)
```

```sh
cd frontend
npm run dev              # UI on http://localhost:5173
```

## Checks

```sh
uv run ruff check . && uv run ruff format --check . && uv run mypy packages apps && uv run pytest
cd frontend && npm run lint && npm run build
```
