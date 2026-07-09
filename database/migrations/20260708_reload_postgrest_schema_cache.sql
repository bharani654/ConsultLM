-- Reload Supabase/PostgREST schema cache after adding consultation_analysis.user_id.
-- Run this in the Supabase SQL editor if the API logs:
-- column consultation_analysis.user_id does not exist

notify pgrst, 'reload schema';
