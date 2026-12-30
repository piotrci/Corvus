# Corvus Cloud Statistics — Cloudflare Worker & D1

Zero-secret, free-tier cloud telemetry and statistics backend for **Corvus** (`https://corvus.expert`), deployed to Cloudflare Workers (`https://corvus-stats.corvus-expert.workers.dev`) with Cloudflare D1 (`corvus-stats`, ID `4c596860-9b84-421d-8085-d46db16689b4`).

## Files

- `schema.sql` — Idempotent D1/SQLite DDL for 9 normalized and pre-aggregated tables (`users`, `flight_sessions`, `user_category_stats`, `user_daily_category_activity`, `global_stats`, `global_category_stats`, `global_daily_set_stats`, `global_country_stats`, `question_feedback`).
- `migrations/0002_perfect_clean_ultimate.sql` — One-time D1 migration adding `perfect_answers`, `clean_sheet_flights` / `is_clean_sheet`, and `ultimate_flights` / `is_ultimate_flight` plus historical backfills from `flight_sessions`.
- `migrations/0003_question_feedback.sql` — Idempotent D1 migration adding the `question_feedback` table and indexes for low-quality question reports.
- `worker.js` — Cloudflare Worker API implementing:
  - `GET /api/health`
  - `POST /api/session` (single atomic `env.DB.batch([...])` write per completed flight)
  - `POST /api/feedback` (low-quality question feedback report stored in `question_feedback`)
  - `GET /api/stats?userId=<uuid>` (single `env.DB.batch([...])` read from pre-aggregated tables; `userHeatmap` bounded to last 90 days)
- `wrangler.toml` — Wrangler configuration bound to `corvus-stats`.

## Privacy & Anti-Spam Design

- **Zero raw IP storage or reads**: The Worker never inspects, logs, hashes, or stores client IP headers or fine coordinates. It reads only coarse Cloudflare edge metadata from `request.cf` (`country`, `region`, `city`, `continent`, `timezone`), sanitized and truncated (`null` if absent; normalized to `'UNK'` in `global_country_stats` when missing or non-ISO-alpha-2).
- **Zero client secrets**: No cloud credentials or API keys live in frontend code.
- **Invisible anti-spam**:
  - Strict `Origin` allowlist (`ALLOWED_ORIGINS`) and `OPTIONS` CORS preflight enforcement.
  - JSON-only payload <= 4096 bytes, closed key allowlist, UUID v4 validation, category/mode allowlists, scoring & duration mathematical invariants, and UTC date/clock-skew bounds.
  - Lightweight 8-bit SHA-256 Proof-of-Work (`proofNonce`, `proofHash` starting with `"00"`), computed client-side in milliseconds with no CAPTCHA or prompt.
  - Server-side `session_id` idempotency, DB-enforced daily uniqueness per `(user_id, played_date_utc, category_id)` (`idx_sessions_user_daily_unique`), 10-second flight cooldown, and 50 flights/day cap per anonymous `user_id`.

## Deployment Instructions

Prerequisites: Node.js + Wrangler (`npm install -g wrangler` or `npx wrangler`).

1. Authenticate Wrangler with your Cloudflare account:
   ```bash
   wrangler login
   ```
2. Verify authentication and inspect the D1 database:
   ```bash
   wrangler whoami
   wrangler d1 list
   ```
3. Apply the idempotent D1 schema to a fresh remote `corvus-stats` database:
   ```bash
   wrangler d1 execute corvus-stats --remote --file=cloudflare/schema.sql
   ```
   *(For an **existing** database created before `question_feedback` existed, run the idempotent migration **before** deploying the updated Worker:)*
   ```bash
   wrangler d1 execute corvus-stats --remote --file=cloudflare/migrations/0003_question_feedback.sql
   ```
   *(For an **existing** database created before Perfect / Clean Sheet / Ultimate Flight scoring, run the one-time migration **before** deploying the updated Worker:)*
   ```bash
   wrangler d1 execute corvus-stats --remote --file=cloudflare/migrations/0002_perfect_clean_ultimate.sql
   ```
4. Verify the tables and seeded `global_stats` row exist remotely:
   ```bash
   wrangler d1 execute corvus-stats --remote --command="SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
   wrangler d1 execute corvus-stats --remote --command="SELECT * FROM global_stats;"
   ```
5. Deploy the Worker (`corvus-stats.corvus-expert.workers.dev`):
   ```bash
   wrangler deploy --config cloudflare/wrangler.toml
   ```
6. Smoke-test the live endpoints:
   ```bash
   curl -sS https://corvus-stats.corvus-expert.workers.dev/api/health
   # Expected: {"ok":true,"service":"corvus-stats"}
   ```

## Local Development with Wrangler

To test locally against a local D1 SQLite instance and a local static HTTP server (`http://localhost:8000` or `http://127.0.0.1:8000`):

1. Initialize the local D1 schema:
   ```bash
   wrangler d1 execute corvus-stats --local --config cloudflare/wrangler.toml --file=cloudflare/schema.sql
   ```
2. Start the Worker locally with `ALLOW_LOCAL_DEV=true`:
   ```bash
   wrangler dev --config cloudflare/wrangler.toml --var ALLOW_LOCAL_DEV:true
   ```
3. In another terminal, serve the static Corvus frontend:
   ```bash
   python3 -m http.server 8000
   ```
4. Point the frontend test/dev override (or `localStorage`) at `http://localhost:8787` during local testing if desired; keep production `wrangler.toml` with `ALLOW_LOCAL_DEV = "false"`.
