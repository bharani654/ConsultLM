# Database Documentation

This folder documents planned PostgreSQL and Supabase database design.

Phase 17 database design:

- [Consultation Analysis Table](consultation-analysis.md)

Phase 21 adds authenticated ownership:

- `consultation_analysis.user_id`
- user-scoped history queries through FastAPI
- migration notes in [Migrations](migrations.md)
