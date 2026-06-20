# Project Detection

Classify a repository by combining signals from manifest files, directory layout, and configuration. A repository can match more than one category (for example full-stack + monorepo).

## Frontend

Signals:

- `package.json` with `react`, `vue`, `svelte`, `next`, `vite`, or `angular`
- `src/components/`, `public/`, `index.html`
- CSS/Tailwind/PostCSS config

## Backend

Signals:

- Server frameworks: Express, Fastify, NestJS, Django, Flask, FastAPI, Spring, Rails, Go net/http
- `routes/`, `controllers/`, `models/`, `migrations/`
- Database config, ORM files, Dockerfile exposing a port

## Full-stack

Signals:

- Frontend and backend signals in the same repository
- `client/` + `server/`, or `apps/web` + `apps/api`

## AI / LLM / RAG

Signals:

- SDKs: `openai`, `anthropic`, `langchain`, `llama-index`
- Vector stores: pinecone, weaviate, chroma, faiss, pgvector
- `prompts/`, `embeddings/`, `retrieval/`, eval harnesses

## Data Pipeline

Signals:

- Airflow, dbt, Spark, Prefect, Dagster, Luigi
- `dags/`, `pipelines/`, `etl/`, scheduled jobs
- Heavy SQL or notebook presence

## Mobile

Signals:

- iOS: `*.xcodeproj`, `Package.swift`, SwiftUI files
- Android: `build.gradle`, `AndroidManifest.xml`
- Cross-platform: React Native, Flutter (`pubspec.yaml`)

## CLI

Signals:

- `bin/` entry points, `argparse`/`click`/`cobra`/`commander`
- `console_scripts` or a single executable entry

## Library

Signals:

- Published package metadata, `exports`/`main`/`module`
- Public API surface, no application entry point
- Emphasis on `tests/` and semantic versioning

## Monorepo

Signals:

- Workspace tooling: pnpm/yarn/npm workspaces, Turborepo, Nx, Lerna, Bazel
- `packages/` or `apps/` with multiple manifests

## Legacy

Signals:

- Old runtimes or pinned outdated dependencies
- Missing or sparse tests, large untyped modules
- Manual deploy steps, little CI
