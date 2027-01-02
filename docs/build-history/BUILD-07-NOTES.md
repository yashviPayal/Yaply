# Build 07 — responsive UX, evidence-based feedback and safeguards

## What changed
- Added mobile-first layout refinements for small phones, tablets, landscape and touch targets.
- Added six English and six Hindi Read Aloud passages, plus a passage switcher.
- Expanded Daily Yap topics and added topic cycling. Discussion topics now use the existing generated topic list rather than always selecting its first item; the conversation thread is visible.
- Made feedback activity-aware. Read Aloud and Pronunciation Studio show exact recognition mismatches from reference-text alignment rather than generic communication tips.
- Added a visible score explanation and component breakdown.
- Kept model feedback grounded in the transcript and explicitly instructed the coach to ignore instructions embedded in user transcripts/topics.
- Added basic per-user request throttles, audio MIME/signature checks, upload size limits already in place, and response security headers.
- Set an explicit signup confirmation redirect using `VITE_AUTH_REDIRECT_URL` (falls back to the current origin); Supabase must allow the matching URL in Auth > URL Configuration.
- Kept Supabase RLS, existing endpoints, attempt storage and provider integrations intact. No database migration is required.

## Score definitions
- Daily Yap / Let's Discuss: deterministic transcript-only practice indicator. Formula:
  `word volume (0–25) + vocabulary variety (0–20) + sentence structure (0–15) + reasoning signal (0 or 20) + example signal (0 or 20) - filler penalty (0–10)`.
  The components are derived from the recognised transcript. This is a heuristic, not a validated communication score.
- Read Aloud / Pronunciation Studio with reference text: `matched reference words / total reference words × 100`, using sequence alignment. This measures speech-recognition text matching only; it is not phoneme-level pronunciation accuracy.
- Progress averages only the transcript practice indicator, not the reference-word-match scores.

## Safeguard limitations
The rate limiter is in-process and resets on restart. It is useful as a basic abuse guard for a single process, but multi-worker/production deployments should use a shared Redis/API-gateway limiter. Configure `ALLOWED_ORIGINS` with the exact deployed frontend origin, and add the deployed frontend URL to Supabase Auth's allowed redirect URLs. Continue to rely on Supabase RLS and keep service-role/API keys server-side.

## Validation
- Backend Python compilation: passed.
- Backend tests: 17 passed.
- FastAPI application import: passed.
- Frontend TSX/TS transpilation syntax checks: passed.
- Full frontend production build was not completed in this environment because dependency installation (`npm ci`) timed out; run `npm ci` and `npm run build` locally before deploying.
- Hindi strings and source files were checked as UTF-8; no database schema changes are included.
