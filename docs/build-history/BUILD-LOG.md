# Yaply Build Log

## Build 01 — Product identity and frontend foundation
- Renamed/reframed the existing communication practice prototype as Yaply.
- Established the playful brand and mobile-first experience.
- Kept the focus on communication practice and actionable feedback, not grammar drills alone.

## Build 02 — Sarvam integration foundation
- Introduced the Saaras v4 transcription and transcript-feedback integration path.
- Established the replaceable service boundary for AI providers.
- Preserved the no-permanent-audio-storage requirement.

## Build 03 — Supabase-backed Daily Yap MVP
- Replaced local Docker/PostgreSQL dependency with Supabase hosted Postgres and Auth.
- Added anonymous guest session, profile, language preference and attempt history.
- Completed Daily Yap recording → Saaras v4 transcription → Sarvam 105B feedback → Bulbul v4 Flash playback.
- Added English and Hindi support.
- Audio is temporarily processed and removed; transcripts and feedback are persisted.

## Build 04 — Accounts, multi-exercise coaching and reusable pronunciation practice
- Added email/password sign-up and sign-in.
- Retained guest trial; guest practice is not persisted to profile/history/progress tables.
- Added Read Aloud with editable reference text and recognition-based word alignment.
- Added Let's Discuss with structured speaking prompts and transcript-based coaching.
- Added grammar correction and improved-response fields to the Sarvam 105B feedback contract.
- Added a standalone Pronunciation Studio and a reusable path from any exercise's feedback into pronunciation practice.
- Tightened RLS policies so anonymous Auth users cannot access saved profiles or attempts.
- Updated README, environment guidance, upgrade script and verification checklist.

## Known technical boundaries
- Saaras v4 provides speech recognition, not a phoneme-level pronunciation score. The current comparison is expected text versus recognized words.
- A real multi-turn discussion partner, Quick Think, Real Life roleplay, richer progress analytics, password reset and production hardening remain future work.
