# ConsultLM

ConsultLM is a planned offline, domain-specific language model for sentiment analysis of consultation comments.

The long-term goal is to build an independent local AI system that can classify consultation feedback without relying on external AI services such as OpenAI, ChatGPT, Gemini, Claude, or cloud-hosted APIs. The project will be built incrementally so that every layer is understandable, testable, and replaceable.

This repository is currently in **Phase 2: Repository Scaffolding**.

No tokenizer, transformer, training, or inference implementation is included in this phase.

## Project Goals

- Build a production-quality full-stack system around consultation sentiment analysis.
- Keep the AI model fully local and offline in the long term.
- Use Clean Architecture so each module has clear responsibility and minimal coupling.
- Document important technical decisions as the system evolves.
- Develop the model step by step instead of treating it as a black box.
- Support future deployment while preserving the ability to run locally.

## Technology Stack

### Frontend

- React
- TypeScript
- Tailwind CSS

### Backend API

- FastAPI
- Python

### AI Layer

- Python
- PyTorch

### Database and Authentication

- Supabase
- PostgreSQL

### Version Control

- Git
- GitHub

### Future Deployment

- Railway

## Complete Project Architecture

ConsultLM should be organized as a modular monorepo. Each major capability should live in its own boundary so the frontend, backend, database, and AI system can evolve independently.

```text
ConsultLM/
  apps/
    web/
    api/
  packages/
    shared/
  ai/
    data/
    experiments/
    models/
    notebooks/
    scripts/
    src/
    tests/
  database/
    migrations/
    seeds/
    schemas/
  docs/
    architecture/
    decisions/
    development/
    ai/
    api/
    database/
    frontend/
    deployment/
  infra/
    railway/
    supabase/
  tests/
    integration/
    e2e/
  tools/
  .github/
    workflows/
  README.md
```

## Recommended Folder Structure

### `apps/`

Contains user-facing and service-facing applications. Each application should be independently runnable and should not directly depend on another app's internal code.

### `apps/web/`

Contains the React, TypeScript, and Tailwind CSS frontend. This app will eventually provide interfaces for entering consultation comments, reviewing sentiment predictions, managing datasets, and viewing analysis results.

Expected future structure:

```text
apps/web/
  src/
    app/
    features/
    shared/
    routes/
    styles/
    tests/
```

### `apps/api/`

Contains the FastAPI backend. This API will coordinate authentication, database access, dataset management, and future local model inference.

Expected future structure:

```text
apps/api/
  src/
    consultlm_api/
      application/
      domain/
      infrastructure/
      interfaces/
  tests/
```

### `packages/`

Contains shared code that is safe to use across applications. Shared packages should be small and stable. This folder should not become a dumping ground for unrelated utilities.

### `packages/shared/`

Contains shared TypeScript contracts, validation schemas, constants, and API types used by the frontend. Python code should not be placed here unless a separate package boundary is created.

### `ai/`

Contains all local machine learning work. This boundary is intentionally separate from the API so the model can be developed, evaluated, and replaced without changing the application layer.

### `ai/data/`

Contains dataset planning files and local dataset placeholders. Large datasets should not be committed directly to Git unless explicitly approved. The folder should document expected data formats.

Recommended subfolders:

```text
ai/data/
  raw/
  interim/
  processed/
  external/
  README.md
```

### `ai/experiments/`

Contains experiment outputs, metrics, and configuration snapshots. This folder helps compare model approaches over time.

### `ai/models/`

Contains trained model artifacts in future phases. Model files should be versioned carefully because they can become large.

### `ai/notebooks/`

Contains exploratory notebooks for data inspection and model research. Notebook logic should later be moved into tested Python modules before becoming production behavior.

### `ai/scripts/`

Contains command-line scripts for future dataset preparation, evaluation, and controlled training runs. Phase 1 should not include tokenizer, transformer, training, or inference scripts.

### `ai/src/`

Contains production Python modules for the AI layer in future phases. This will eventually hold dataset loading, preprocessing, model components, training orchestration, evaluation, and inference adapters.

### `ai/tests/`

Contains unit tests for AI-layer code. Future tests should verify preprocessing, dataset validation, metrics, reproducibility, and model interface behavior.

### `database/`

Contains database schema planning, migrations, seed data, and Supabase-related SQL. Database structure should be versioned and reviewed like application code.

### `database/migrations/`

Contains ordered SQL migration files for PostgreSQL/Supabase.

### `database/seeds/`

Contains controlled seed data for local development and test environments.

### `database/schemas/`

Contains schema documentation and table design notes.

### `docs/`

Contains long-form project documentation. Important decisions should live here instead of being hidden in code comments or chat history.

### `docs/architecture/`

Documents the overall system architecture, module boundaries, data flow, and Clean Architecture rules.

### `docs/decisions/`

Contains Architecture Decision Records. Every meaningful technical decision should be recorded with context, decision, alternatives, and consequences.

### `docs/development/`

Contains local setup, coding standards, testing instructions, contribution workflow, and developer onboarding notes.

### `docs/ai/`

Documents dataset assumptions, labeling strategy, model design notes, evaluation metrics, and future training plans.

### `docs/api/`

Documents backend API design, endpoints, request/response contracts, authentication flow, and error conventions.

### `docs/database/`

Documents database schema, table ownership, row-level security assumptions, and migration strategy.

### `docs/frontend/`

Documents frontend structure, routing, state management, component conventions, and design system decisions.

### `docs/deployment/`

Documents future Railway deployment planning, environment variables, release checklist, and rollback process.

### `infra/`

Contains infrastructure configuration that supports deployment or managed services.

### `infra/railway/`

Reserved for future Railway configuration and deployment documentation.

### `infra/supabase/`

Reserved for Supabase local development configuration, policies, and environment notes.

### `tests/`

Contains cross-module tests that verify behavior across application boundaries.

### `tests/integration/`

Contains tests for interactions between the API, database, and future AI service boundary.

### `tests/e2e/`

Contains end-to-end workflow tests for complete user journeys.

### `tools/`

Contains development utilities that do not belong to a single application. Scripts here should be documented and safe to run.

### `.github/workflows/`

Contains future CI workflows for linting, testing, type checking, and build verification.

## Overall Software Architecture

ConsultLM should follow Clean Architecture with clear dependency direction:

```text
Interfaces -> Application -> Domain
Infrastructure -> Application -> Domain
```

The domain layer should not depend on frameworks, databases, HTTP clients, React, Supabase, or PyTorch. Framework-specific details should live at the edges.

### Domain Layer

Defines core business concepts and rules.

Future examples:

- Consultation comment
- Sentiment label
- Dataset record
- Prediction result
- Model evaluation result

### Application Layer

Defines use cases and workflows.

Future examples:

- Submit a consultation comment for analysis
- Save a labeled training example
- Retrieve prediction history
- Validate uploaded dataset rows
- Compare model evaluation runs

### Infrastructure Layer

Implements external details.

Future examples:

- PostgreSQL repositories
- Supabase authentication adapters
- Local filesystem model artifact storage
- PyTorch model loading adapter

### Interface Layer

Exposes the system to users and clients.

Future examples:

- FastAPI routes
- React screens
- CLI scripts
- Admin dataset tools

## Development Roadmap: 14-Day Plan

### Day 1: Planning and Repository Foundation

- Finalize project vision.
- Create the initial README.
- Define high-level architecture and project boundaries.
- Document what will not be implemented in Phase 1.

### Day 2: Documentation Foundation

- Create the `docs/` structure.
- Add initial architecture notes.
- Add the first Architecture Decision Record template.
- Document Clean Architecture dependency rules.

### Day 3: Backend Planning

- Design the FastAPI module structure.
- Define backend layers: domain, application, infrastructure, and interfaces.
- Draft API conventions for errors, validation, and response formats.

### Day 4: Database Planning

- Design initial PostgreSQL entities.
- Plan Supabase authentication usage.
- Document row-level security assumptions.
- Draft migration naming conventions.

### Day 5: Frontend Planning

- Design React application folder structure.
- Define route strategy.
- Define component organization rules.
- Document Tailwind usage conventions.

### Day 6: Dataset Planning

- Define the dataset format.
- Define label taxonomy.
- Document quality rules for consultation comments.
- Plan train, validation, and test splits.

### Day 7: AI Layer Planning

- Define AI package boundaries.
- Document future preprocessing responsibilities.
- Document future model lifecycle: data, experiment, training, evaluation, inference.
- Confirm that no model implementation is added yet.

### Day 8: Local Development Setup Planning

- Plan local environment variables.
- Define Python and Node version strategy.
- Plan local Supabase setup.
- Document expected developer commands.

### Day 9: Testing Strategy

- Define unit, integration, and end-to-end testing responsibilities.
- Plan test naming conventions.
- Document minimum test expectations for each phase.

### Day 10: Security and Privacy Planning

- Document offline AI requirements.
- Define rules for handling consultation comments.
- Plan local data storage expectations.
- Document what data must never be sent to external AI APIs.

### Day 11: CI and Quality Planning

- Plan GitHub Actions workflows.
- Define linting, formatting, type checking, and test gates.
- Decide which checks are required before merging.

### Day 12: Deployment Planning

- Draft future Railway deployment architecture.
- Identify environment variables.
- Document separation between local AI execution and deployed web/API services.

### Day 13: First Implementation Readiness Review

- Review architecture documentation.
- Confirm module boundaries.
- Identify the smallest safe implementation step for Phase 2.
- Create issues for the next phase.

### Day 14: Phase 1 Finalization

- Validate documentation completeness.
- Review README clarity.
- Confirm that no model implementation has been added.
- Prepare Phase 2 plan.

## Technical Documentation Structure

Recommended documentation files:

```text
docs/
  architecture/
    system-overview.md
    clean-architecture.md
    module-boundaries.md
    data-flow.md
  decisions/
    adr-template.md
    0001-use-clean-architecture.md
    0002-local-first-ai-requirement.md
  development/
    local-setup.md
    coding-standards.md
    testing-strategy.md
    git-workflow.md
  ai/
    dataset-design.md
    labeling-guidelines.md
    model-roadmap.md
    evaluation-metrics.md
  api/
    api-design.md
    error-handling.md
    authentication.md
  database/
    schema-overview.md
    migrations.md
    security-policies.md
  frontend/
    frontend-architecture.md
    component-guidelines.md
    styling-guidelines.md
  deployment/
    railway-plan.md
    environment-variables.md
    release-checklist.md
```

## Required Python Packages

The following packages are recommended for future phases. They should be installed only when the relevant phase begins.

### Backend API

- `fastapi`: Web API framework.
- `uvicorn`: ASGI server for local development.
- `pydantic`: Data validation and settings models.
- `pydantic-settings`: Environment-based configuration.
- `python-dotenv`: Local environment loading.

### Database

- `sqlalchemy`: Database ORM and query toolkit.
- `alembic`: Database migrations.
- `asyncpg`: PostgreSQL async driver.
- `psycopg`: PostgreSQL driver for synchronous tooling where needed.

### Authentication and Security

- `python-jose`: JWT handling if backend-side token verification is needed.
- `passlib`: Password hashing utilities if local auth is ever required.

### AI and Machine Learning

- `torch`: PyTorch model development.
- `numpy`: Numerical processing.
- `pandas`: Dataset inspection and tabular preprocessing.
- `scikit-learn`: Metrics, baselines, and dataset splitting.
- `matplotlib`: Training and evaluation visualizations.
- `tqdm`: Progress reporting for long-running local jobs.

### Testing and Quality

- `pytest`: Python testing framework.
- `pytest-asyncio`: Async test support.
- `httpx`: API client for FastAPI tests.
- `ruff`: Linting and formatting.
- `mypy`: Static type checking.

## Dataset Structure Required for Training

The dataset should be simple, auditable, and designed for sentiment classification.

Recommended canonical format:

```csv
id,comment_text,sentiment,label_source,domain,created_at,notes
1,"The consultation process was clear and helpful.",positive,human,public_consultation,2026-07-01,""
2,"The response did not address the main concern.",negative,human,public_consultation,2026-07-01,""
3,"The proposal is acceptable, but some details are missing.",mixed,human,public_consultation,2026-07-01,""
```

### Required Fields

- `id`: Stable unique record identifier.
- `comment_text`: Raw consultation comment text.
- `sentiment`: Target label.
- `label_source`: Source of the label, such as `human`, `reviewed`, or `imported`.
- `domain`: Consultation domain or category.
- `created_at`: Date the record was created or imported.
- `notes`: Optional reviewer notes.

### Recommended Sentiment Labels

- `positive`
- `negative`
- `neutral`
- `mixed`
- `unclear`

### Dataset Splits

Recommended split strategy:

- Training: 70 percent.
- Validation: 15 percent.
- Test: 15 percent.

The test set should be kept stable and should not be used for model decisions during experimentation.

### Dataset Quality Rules

- Remove personally identifiable information before training.
- Preserve the original comment text unless a separate cleaned field is created.
- Keep label guidelines consistent.
- Use human-reviewed labels for high-quality evaluation.
- Track ambiguous comments instead of forcing unreliable labels.
- Keep duplicates visible during review before removing them.

## Development Phases

### Phase 1: Project Planning and Architecture

Define the repository structure, architecture, documentation strategy, roadmap, and dataset expectations. No model code is implemented.

### Phase 2: Repository Scaffolding

Create the actual folder structure, project configuration files, documentation files, and empty module boundaries.

### Phase 3: Backend Foundation

Create a minimal FastAPI application with health checks, configuration, dependency structure, and test setup.

### Phase 4: Database Foundation

Set up Supabase and PostgreSQL schema planning, migrations, local development configuration, and authentication assumptions.

### Phase 5: Frontend Foundation

Create the React, TypeScript, and Tailwind frontend with basic routing and application shell.

### Phase 6: Dataset Management

Add dataset validation, upload planning, labeling workflows, and local dataset storage rules.

### Phase 7: Baseline Sentiment Analysis

Implement simple non-neural baselines before building a language model. This gives measurable comparison points.

### Phase 8: Tokenizer Research

Design and evaluate tokenization options. No tokenizer should be added before its design is documented.

### Phase 9: Model Architecture Research

Document model options and decide the first small architecture to implement.

### Phase 10: Training Pipeline

Create controlled local training workflows, reproducible configuration, metrics, and model artifact storage.

### Phase 11: Evaluation and Error Analysis

Measure performance, inspect failures, improve labels, and document limitations.

### Phase 12: Local Inference Integration

Connect the trained local model to the FastAPI backend through a clean interface.

### Phase 13: Application Workflows

Build user-facing workflows for entering comments, receiving sentiment predictions, and reviewing history.

### Phase 14: Deployment Preparation

Prepare frontend and backend deployment while keeping model inference local or explicitly separated according to privacy requirements.

## Important Architectural Decisions

### Use a Monorepo

A monorepo keeps frontend, backend, AI, database, documentation, and infrastructure planning in one place. This is useful while the project is young and architecture is still evolving.

### Keep AI Separate from API

The AI layer should not be embedded directly inside API route handlers. The API should depend on a stable model interface so future models can be swapped without rewriting application workflows.

### Keep the Domain Framework-Free

Core business concepts should not depend on React, FastAPI, Supabase, or PyTorch. This protects the project from framework-driven design.

### Start with Documentation Before Implementation

ConsultLM is intended to be understood deeply. Planning documents, decision records, and dataset design should exist before model implementation begins.

### Avoid External AI APIs

The long-term model must run offline. External AI APIs should not be used for training, inference, labeling, summarization, or hidden processing unless a future decision explicitly documents a temporary exception.

## Phase 1 Non-Goals

The following are intentionally excluded from this phase:

- Tokenizer implementation.
- Transformer implementation.
- Training pipeline implementation.
- Inference implementation.
- API endpoint implementation.
- Frontend implementation.
- Supabase schema implementation.
- Deployment configuration.

## Next Step

The recommended next step is **Phase 2: Repository Scaffolding**, where the planned folder structure and documentation files are created without adding model logic.
