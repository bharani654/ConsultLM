# Security Policies

Supabase row-level security should be planned before application data is exposed.

Phase 21 adds application-level user scoping:

- prediction rows include `user_id`
- FastAPI verifies the Supabase access token
- FastAPI saves rows for the authenticated user
- FastAPI filters history by authenticated user

Future policy documentation should define:

- Which users can read consultation comments.
- Which users can create labels.
- Which users can view model predictions.
- Which administrative actions require elevated access.

Database row-level security policies are still not implemented in this phase.
