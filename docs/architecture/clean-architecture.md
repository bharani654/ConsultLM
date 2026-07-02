# Clean Architecture

ConsultLM should follow Clean Architecture so business rules remain independent from frameworks and external services.

The intended dependency direction is:

```text
Interfaces -> Application -> Domain
Infrastructure -> Application -> Domain
```

The domain layer must not depend on React, FastAPI, Supabase, PostgreSQL, PyTorch, Railway, or any external API.

Framework-specific details should stay at the edges of the system.
