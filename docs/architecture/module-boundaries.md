# Module Boundaries

Each top-level folder owns a distinct responsibility.

- `apps/` owns runnable applications.
- `packages/` owns small shared packages.
- `ai/` owns local machine learning research and future offline model behavior.
- `database/` owns schema planning, migrations, and seed boundaries.
- `docs/` owns durable project knowledge.
- `infra/` owns deployment and managed-service configuration planning.
- `tests/` owns cross-module verification.
- `tools/` owns developer utilities that are not part of product runtime.

Modules should communicate through documented interfaces instead of reaching into one another's internals.
