-- Migration 0003: Add question_feedback table for low-quality question reports
-- Safe & idempotent; run against the live D1 database before deploying the updated Worker:
--   wrangler d1 execute corvus-stats --remote --file=cloudflare/migrations/0003_question_feedback.sql

CREATE TABLE IF NOT EXISTS question_feedback (
  feedback_id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  username TEXT,
  session_id TEXT,
  challenge_id TEXT,
  puzzle_id TEXT,
  category_id TEXT NOT NULL,
  mode TEXT NOT NULL,
  played_date_utc TEXT NOT NULL,
  question_index INTEGER,
  question_source TEXT,
  difficulty TEXT,
  statements_text TEXT NOT NULL,
  lie_letter TEXT,
  answered INTEGER NOT NULL DEFAULT 0,
  was_correct INTEGER,
  selected_letter TEXT,
  country TEXT,
  region TEXT,
  city TEXT,
  reported_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_question_feedback_puzzle
  ON question_feedback(puzzle_id, reported_at DESC);

CREATE INDEX IF NOT EXISTS idx_question_feedback_user_time
  ON question_feedback(user_id, reported_at DESC);

CREATE INDEX IF NOT EXISTS idx_question_feedback_date
  ON question_feedback(played_date_utc DESC, category_id ASC);

CREATE UNIQUE INDEX IF NOT EXISTS idx_question_feedback_dedup
  ON question_feedback(user_id, session_id, puzzle_id)
  WHERE session_id IS NOT NULL AND puzzle_id IS NOT NULL;
