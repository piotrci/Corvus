-- Corvus Cloud Statistics & Global Telemetry — Cloudflare D1 (SQLite) Schema
-- Idempotent DDL + seed; safe to re-run via:
--   wrangler d1 execute corvus-stats --remote --file=cloudflare/schema.sql

CREATE TABLE IF NOT EXISTS users (
  user_id TEXT PRIMARY KEY,
  username TEXT NOT NULL,
  country TEXT,
  region TEXT,
  city TEXT,
  continent TEXT,
  timezone TEXT,
  first_seen_at TEXT NOT NULL,
  last_seen_at TEXT NOT NULL,
  last_flight_at INTEGER NOT NULL DEFAULT 0,
  flights_today_date TEXT,
  flights_today_count INTEGER NOT NULL DEFAULT 0,
  total_flights INTEGER NOT NULL DEFAULT 0,
  daily_flights INTEGER NOT NULL DEFAULT 0,
  endless_flights INTEGER NOT NULL DEFAULT 0,
  total_score INTEGER NOT NULL DEFAULT 0,
  total_possible_score INTEGER NOT NULL DEFAULT 0,
  total_correct INTEGER NOT NULL DEFAULT 0,
  total_questions INTEGER NOT NULL DEFAULT 0,
  best_flight_score INTEGER NOT NULL DEFAULT 0,
  perfect_flights INTEGER NOT NULL DEFAULT 0,
  perfect_answers INTEGER NOT NULL DEFAULT 0,
  clean_sheet_flights INTEGER NOT NULL DEFAULT 0,
  ultimate_flights INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS flight_sessions (
  session_id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  mode TEXT NOT NULL,
  category_id TEXT NOT NULL,
  challenge_id TEXT,
  puzzle_ids TEXT,
  score INTEGER NOT NULL,
  max_score INTEGER NOT NULL,
  correct_count INTEGER NOT NULL,
  total_questions INTEGER NOT NULL,
  accuracy_pct REAL NOT NULL,
  duration_ms INTEGER NOT NULL,
  avg_time_sec REAL NOT NULL,
  max_streak INTEGER NOT NULL,
  is_perfect INTEGER NOT NULL DEFAULT 0,
  perfect_answers INTEGER NOT NULL DEFAULT 0,
  is_clean_sheet INTEGER NOT NULL DEFAULT 0,
  is_ultimate_flight INTEGER NOT NULL DEFAULT 0,
  played_date_utc TEXT NOT NULL,
  played_at TEXT NOT NULL,
  country TEXT,
  region TEXT,
  city TEXT
);

CREATE INDEX IF NOT EXISTS idx_sessions_user_time
  ON flight_sessions(user_id, played_at DESC);

CREATE UNIQUE INDEX IF NOT EXISTS idx_sessions_user_daily_unique
  ON flight_sessions(user_id, played_date_utc, category_id)
  WHERE mode = 'daily';

CREATE INDEX IF NOT EXISTS idx_sessions_cat_date
  ON flight_sessions(category_id, played_date_utc);

CREATE TABLE IF NOT EXISTS user_category_stats (
  user_id TEXT NOT NULL,
  category_id TEXT NOT NULL,
  flights_count INTEGER NOT NULL DEFAULT 0,
  daily_flights INTEGER NOT NULL DEFAULT 0,
  endless_flights INTEGER NOT NULL DEFAULT 0,
  total_score INTEGER NOT NULL DEFAULT 0,
  daily_total_score INTEGER NOT NULL DEFAULT 0,
  endless_total_score INTEGER NOT NULL DEFAULT 0,
  total_possible_score INTEGER NOT NULL DEFAULT 0,
  best_score INTEGER NOT NULL DEFAULT 0,
  total_correct INTEGER NOT NULL DEFAULT 0,
  total_questions INTEGER NOT NULL DEFAULT 0,
  total_duration_ms INTEGER NOT NULL DEFAULT 0,
  perfect_flights INTEGER NOT NULL DEFAULT 0,
  perfect_answers INTEGER NOT NULL DEFAULT 0,
  clean_sheet_flights INTEGER NOT NULL DEFAULT 0,
  ultimate_flights INTEGER NOT NULL DEFAULT 0,
  last_played_date_utc TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  PRIMARY KEY (user_id, category_id)
);

CREATE TABLE IF NOT EXISTS user_daily_category_activity (
  user_id TEXT NOT NULL,
  played_date_utc TEXT NOT NULL,
  category_id TEXT NOT NULL,
  flights_count INTEGER NOT NULL DEFAULT 0,
  daily_flights INTEGER NOT NULL DEFAULT 0,
  endless_flights INTEGER NOT NULL DEFAULT 0,
  total_score INTEGER NOT NULL DEFAULT 0,
  daily_total_score INTEGER NOT NULL DEFAULT 0,
  endless_total_score INTEGER NOT NULL DEFAULT 0,
  best_score INTEGER NOT NULL DEFAULT 0,
  total_correct INTEGER NOT NULL DEFAULT 0,
  total_questions INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (user_id, played_date_utc, category_id)
);

CREATE TABLE IF NOT EXISTS global_stats (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  total_flights INTEGER NOT NULL DEFAULT 0,
  daily_flights INTEGER NOT NULL DEFAULT 0,
  endless_flights INTEGER NOT NULL DEFAULT 0,
  unique_users INTEGER NOT NULL DEFAULT 0,
  total_score INTEGER NOT NULL DEFAULT 0,
  total_possible_score INTEGER NOT NULL DEFAULT 0,
  total_correct INTEGER NOT NULL DEFAULT 0,
  total_questions INTEGER NOT NULL DEFAULT 0,
  perfect_flights INTEGER NOT NULL DEFAULT 0,
  perfect_answers INTEGER NOT NULL DEFAULT 0,
  clean_sheet_flights INTEGER NOT NULL DEFAULT 0,
  ultimate_flights INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);

INSERT OR IGNORE INTO global_stats (id, updated_at)
VALUES (1, datetime('now'));

CREATE TABLE IF NOT EXISTS global_category_stats (
  category_id TEXT PRIMARY KEY NOT NULL,
  flights_count INTEGER NOT NULL DEFAULT 0,
  daily_flights INTEGER NOT NULL DEFAULT 0,
  endless_flights INTEGER NOT NULL DEFAULT 0,
  total_score INTEGER NOT NULL DEFAULT 0,
  daily_total_score INTEGER NOT NULL DEFAULT 0,
  endless_total_score INTEGER NOT NULL DEFAULT 0,
  total_possible_score INTEGER NOT NULL DEFAULT 0,
  total_correct INTEGER NOT NULL DEFAULT 0,
  total_questions INTEGER NOT NULL DEFAULT 0,
  best_score INTEGER NOT NULL DEFAULT 0,
  perfect_flights INTEGER NOT NULL DEFAULT 0,
  perfect_answers INTEGER NOT NULL DEFAULT 0,
  clean_sheet_flights INTEGER NOT NULL DEFAULT 0,
  ultimate_flights INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS global_daily_set_stats (
  challenge_id TEXT PRIMARY KEY NOT NULL,
  set_type TEXT NOT NULL DEFAULT 'daily',
  played_date_utc TEXT NOT NULL,
  category_id TEXT NOT NULL,
  puzzle_ids TEXT,
  flights_count INTEGER NOT NULL DEFAULT 0,
  total_score INTEGER NOT NULL DEFAULT 0,
  total_possible_score INTEGER NOT NULL DEFAULT 0,
  total_correct INTEGER NOT NULL DEFAULT 0,
  total_questions INTEGER NOT NULL DEFAULT 0,
  best_score INTEGER NOT NULL DEFAULT 0,
  perfect_flights INTEGER NOT NULL DEFAULT 0,
  perfect_answers INTEGER NOT NULL DEFAULT 0,
  clean_sheet_flights INTEGER NOT NULL DEFAULT 0,
  ultimate_flights INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_global_daily_sets_date
  ON global_daily_set_stats(played_date_utc DESC, category_id ASC);

CREATE TABLE IF NOT EXISTS global_country_stats (
  country TEXT PRIMARY KEY NOT NULL,
  flights_count INTEGER NOT NULL DEFAULT 0,
  total_score INTEGER NOT NULL DEFAULT 0,
  unique_users INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL
);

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
