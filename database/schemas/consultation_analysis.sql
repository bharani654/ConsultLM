-- ConsultLM Phase 17 database schema design.
-- This file defines the planned Supabase PostgreSQL table for storing
-- local analysis results. It is not wired to the frontend or API yet.

create extension if not exists pgcrypto;

create table if not exists public.consultation_analysis (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null,
  comment text not null,
  sentiment text not null,
  emotion text not null,
  topic text not null,
  sentiment_confidence numeric(5, 4),
  emotion_confidence numeric(5, 4),
  topic_confidence numeric(5, 4),
  issue_category text,
  responsible_department text,
  priority text,
  severity text,
  suggested_action text,
  ai_summary text,
  escalation_level text,
  estimated_resolution_time text,
  created_at timestamptz not null default now(),

  constraint consultation_analysis_comment_not_blank
    check (length(btrim(comment)) > 0),
  constraint consultation_analysis_sentiment_allowed
    check (sentiment in ('Positive', 'Negative', 'Neutral', 'Mixed')),
  constraint consultation_analysis_emotion_allowed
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
  constraint consultation_analysis_topic_allowed
    check (
      topic in (
        'healthcare',
        'education',
        'transport',
        'public_services',
        'government_schemes',
        'general'
      )
    ),
  constraint consultation_analysis_priority_allowed
    check (priority is null or priority in ('Low', 'Medium', 'High')),
  constraint consultation_analysis_severity_allowed
    check (severity is null or severity in ('Minor', 'Moderate', 'Major')),
  constraint consultation_analysis_sentiment_confidence_range
    check (sentiment_confidence is null or sentiment_confidence between 0 and 1),
  constraint consultation_analysis_emotion_confidence_range
    check (emotion_confidence is null or emotion_confidence between 0 and 1),
  constraint consultation_analysis_topic_confidence_range
    check (topic_confidence is null or topic_confidence between 0 and 1)
);

create index if not exists consultation_analysis_created_at_idx
  on public.consultation_analysis (created_at desc);

create index if not exists consultation_analysis_user_created_at_idx
  on public.consultation_analysis (user_id, created_at desc);

create index if not exists consultation_analysis_sentiment_idx
  on public.consultation_analysis (sentiment);

create index if not exists consultation_analysis_topic_idx
  on public.consultation_analysis (topic);

create index if not exists consultation_analysis_priority_idx
  on public.consultation_analysis (priority);

create index if not exists consultation_analysis_department_idx
  on public.consultation_analysis (responsible_department);
