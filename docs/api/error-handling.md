# API Error Handling

Future API errors should be consistent, typed, and safe to expose to clients.

Planned conventions:

- Use predictable error response shapes.
- Avoid leaking secrets or stack traces.
- Distinguish validation errors from application errors.
- Log enough context for local debugging without exposing sensitive comment text unnecessarily.
