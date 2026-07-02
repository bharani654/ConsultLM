# Data Flow

The intended future data flow is:

```text
Frontend -> Backend API -> Application Use Case -> Domain Rule
Backend API -> Database Adapter -> PostgreSQL
Backend API -> Model Adapter -> Local AI Model
```

Consultation comments should not be sent to external AI services.

The local AI model boundary should remain replaceable so early baselines, later neural models, and final offline models can share the same application-facing contract.
