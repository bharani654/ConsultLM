-- Phase 21 migration for existing consultation_analysis tables.
-- Adds Supabase Auth ownership for saved prediction history.

alter table public.consultation_analysis
  add column if not exists user_id uuid;

create index if not exists consultation_analysis_user_created_at_idx
  on public.consultation_analysis (user_id, created_at desc);

-- After applying this migration, backfill or remove any legacy rows without a user_id.
-- Then enforce NOT NULL:
--
-- alter table public.consultation_analysis
--   alter column user_id set not null;
