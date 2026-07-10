-- Phase 24 migration: store deterministic recommendation and decision-support fields.

alter table public.consultation_analysis
  add column if not exists issue_category text,
  add column if not exists responsible_department text,
  add column if not exists priority text,
  add column if not exists severity text,
  add column if not exists suggested_action text,
  add column if not exists ai_summary text,
  add column if not exists escalation_level text,
  add column if not exists estimated_resolution_time text;

alter table public.consultation_analysis
  drop constraint if exists consultation_analysis_emotion_allowed,
  drop constraint if exists consultation_analysis_topic_allowed;

alter table public.consultation_analysis
  add constraint consultation_analysis_emotion_allowed
    check (
      emotion in (
        'none',
        'approval',
        'gratitude',
        'satisfaction',
        'happiness',
        'hope',
        'trust',
        'concern',
        'frustration',
        'anger',
        'disappointment',
        'fear',
        'confusion',
        'skepticism',
        'sadness',
        'urgency',
        'neutral'
      )
    ),
  add constraint consultation_analysis_topic_allowed
    check (
      topic in (
        'healthcare',
        'education',
        'transport',
        'public_services',
        'government_schemes',
        'general'
      )
    );

alter table public.consultation_analysis
  drop constraint if exists consultation_analysis_priority_allowed,
  drop constraint if exists consultation_analysis_severity_allowed;

alter table public.consultation_analysis
  add constraint consultation_analysis_priority_allowed
    check (priority is null or priority in ('Low', 'Medium', 'High')),
  add constraint consultation_analysis_severity_allowed
    check (severity is null or severity in ('Minor', 'Moderate', 'Major'));

create index if not exists consultation_analysis_priority_idx
  on public.consultation_analysis (priority);

create index if not exists consultation_analysis_department_idx
  on public.consultation_analysis (responsible_department);
