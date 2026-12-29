-- Migration 0002: Add Perfect Answers, Clean Sheet Flights, and Ultimate Flights
-- Run ONCE against an existing D1 database created before these columns existed:
--   wrangler d1 execute corvus-stats --remote --file=cloudflare/migrations/0002_perfect_clean_ultimate.sql
--
-- New fresh installs using cloudflare/schema.sql already include these columns.
-- Historical perfect_flights / is_perfect rows map cleanly to Clean Sheet flights
-- (7/7 correct answers); Ultimate Flights and per-question Perfect Answers start at 0
-- except where historical flight_sessions achieved score === max_score (all 100s).

ALTER TABLE users ADD COLUMN perfect_answers INTEGER NOT NULL DEFAULT 0;
ALTER TABLE users ADD COLUMN clean_sheet_flights INTEGER NOT NULL DEFAULT 0;
ALTER TABLE users ADD COLUMN ultimate_flights INTEGER NOT NULL DEFAULT 0;

ALTER TABLE flight_sessions ADD COLUMN perfect_answers INTEGER NOT NULL DEFAULT 0;
ALTER TABLE flight_sessions ADD COLUMN is_clean_sheet INTEGER NOT NULL DEFAULT 0;
ALTER TABLE flight_sessions ADD COLUMN is_ultimate_flight INTEGER NOT NULL DEFAULT 0;

ALTER TABLE user_category_stats ADD COLUMN perfect_answers INTEGER NOT NULL DEFAULT 0;
ALTER TABLE user_category_stats ADD COLUMN clean_sheet_flights INTEGER NOT NULL DEFAULT 0;
ALTER TABLE user_category_stats ADD COLUMN ultimate_flights INTEGER NOT NULL DEFAULT 0;

ALTER TABLE global_stats ADD COLUMN perfect_answers INTEGER NOT NULL DEFAULT 0;
ALTER TABLE global_stats ADD COLUMN clean_sheet_flights INTEGER NOT NULL DEFAULT 0;
ALTER TABLE global_stats ADD COLUMN ultimate_flights INTEGER NOT NULL DEFAULT 0;

ALTER TABLE global_category_stats ADD COLUMN perfect_answers INTEGER NOT NULL DEFAULT 0;
ALTER TABLE global_category_stats ADD COLUMN clean_sheet_flights INTEGER NOT NULL DEFAULT 0;
ALTER TABLE global_category_stats ADD COLUMN ultimate_flights INTEGER NOT NULL DEFAULT 0;

ALTER TABLE global_daily_set_stats ADD COLUMN perfect_answers INTEGER NOT NULL DEFAULT 0;
ALTER TABLE global_daily_set_stats ADD COLUMN clean_sheet_flights INTEGER NOT NULL DEFAULT 0;
ALTER TABLE global_daily_set_stats ADD COLUMN ultimate_flights INTEGER NOT NULL DEFAULT 0;

-- Backfill historical 7/7 all-correct flights as Clean Sheets
UPDATE flight_sessions
SET is_clean_sheet = 1
WHERE total_questions >= 7 AND correct_count = total_questions;

-- Backfill historical 7/7 700/700 flights as Ultimate Flights (every answer scored 100)
UPDATE flight_sessions
SET is_ultimate_flight = 1,
    perfect_answers = total_questions
WHERE total_questions >= 7 AND correct_count = total_questions AND score = max_score;

-- Backfill aggregate clean_sheet_flights from legacy perfect_flights counters
-- (Note: aggregates preserve historical 7/7 totals when flight_sessions is present.)
UPDATE users
SET clean_sheet_flights = COALESCE(
  (SELECT SUM(fs.is_clean_sheet) FROM flight_sessions fs WHERE fs.user_id = users.user_id),
  perfect_flights
),
ultimate_flights = COALESCE(
  (SELECT SUM(fs.is_ultimate_flight) FROM flight_sessions fs WHERE fs.user_id = users.user_id),
  0
),
perfect_answers = COALESCE(
  (SELECT SUM(fs.perfect_answers) FROM flight_sessions fs WHERE fs.user_id = users.user_id),
  0
);

UPDATE user_category_stats
SET clean_sheet_flights = COALESCE(
  (SELECT SUM(fs.is_clean_sheet) FROM flight_sessions fs
   WHERE fs.user_id = user_category_stats.user_id AND fs.category_id = user_category_stats.category_id),
  perfect_flights
),
ultimate_flights = COALESCE(
  (SELECT SUM(fs.is_ultimate_flight) FROM flight_sessions fs
   WHERE fs.user_id = user_category_stats.user_id AND fs.category_id = user_category_stats.category_id),
  0
),
perfect_answers = COALESCE(
  (SELECT SUM(fs.perfect_answers) FROM flight_sessions fs
   WHERE fs.user_id = user_category_stats.user_id AND fs.category_id = user_category_stats.category_id),
  0
);

UPDATE global_category_stats
SET clean_sheet_flights = COALESCE(
  (SELECT SUM(fs.is_clean_sheet) FROM flight_sessions fs
   WHERE fs.category_id = global_category_stats.category_id),
  perfect_flights
),
ultimate_flights = COALESCE(
  (SELECT SUM(fs.is_ultimate_flight) FROM flight_sessions fs
   WHERE fs.category_id = global_category_stats.category_id),
  0
),
perfect_answers = COALESCE(
  (SELECT SUM(fs.perfect_answers) FROM flight_sessions fs
   WHERE fs.category_id = global_category_stats.category_id),
  0
);

UPDATE global_daily_set_stats
SET clean_sheet_flights = COALESCE(
  (SELECT SUM(fs.is_clean_sheet) FROM flight_sessions fs
   WHERE fs.challenge_id = global_daily_set_stats.challenge_id),
  perfect_flights
),
ultimate_flights = COALESCE(
  (SELECT SUM(fs.is_ultimate_flight) FROM flight_sessions fs
   WHERE fs.challenge_id = global_daily_set_stats.challenge_id),
  0
),
perfect_answers = COALESCE(
  (SELECT SUM(fs.perfect_answers) FROM flight_sessions fs
   WHERE fs.challenge_id = global_daily_set_stats.challenge_id),
  0
);

UPDATE global_stats
SET clean_sheet_flights = COALESCE(
  (SELECT SUM(is_clean_sheet) FROM flight_sessions),
  perfect_flights
),
ultimate_flights = COALESCE(
  (SELECT SUM(is_ultimate_flight) FROM flight_sessions),
  0
),
perfect_answers = COALESCE(
  (SELECT SUM(perfect_answers) FROM flight_sessions),
  0
)
WHERE id = 1;
