# Yaply — Build 04

**A little yap. A lot of growth.**

Build 04 turns Yaply from a guest-only Daily Yap MVP into an account-based communication coach. It adds email/password accounts, a no-save guest trial, Read Aloud, Let's Discuss, grammar corrections, and a reusable Pronunciation Studio.

## What's new in Build 04

### Accounts and guest trial
- Email/password sign-up and sign-in through Supabase Auth.
- Guest trial remains available without registration.
- Guest users can record, transcribe and receive feedback, but attempts, transcripts, profiles and progress are not written to Yaply's database.
- Signed-in users get a profile, saved attempts, history, streak and progress.
- Existing anonymous sessions from Build 03 continue to work as guest sessions.

### Practice modules
- **Daily Yap:** open-ended one-minute speaking prompt.
- **Read Aloud:** user reads a supplied or editable passage; Yaply compares the reference words with Saaras' recognized transcript.
- **Let's Discuss:** user answers a discussion question; Sarvam 105B evaluates clarity, reasoning, structure and language.
- **Pronunciation Studio:** reusable practice area for reading a word, sentence or passage aloud. The same pronunciation practice can be opened from any activity's feedback.

### Coaching feedback
- Grammar corrections: original phrase, suggested correction and explanation (when returned by Sarvam 105B).
- Better response: a clearer version that preserves the speaker's intended meaning.
- Existing strengths, improvements, score, transcript metrics and Bulbul spoken feedback remain.
- Read Aloud / Pronunciation Studio adds a reference-to-transcript word match, missed words and different/extra recognized words.

## Important pronunciation limitation

Build 04 does **not** claim phoneme-level pronunciation scoring. Saaras v4 is a speech-recognition model, not a dedicated pronunciation-assessment model. The pronunciation panel compares the expected text with the words Saaras recognized. This can identify words that may need another attempt, but it cannot reliably distinguish accent, phoneme quality, intonation or vocal confidence. Treat the percentage as a *recognized-word match*, not a pronunciation grade. The module is deliberately reusable so a dedicated acoustic assessment service can be added later without rebuilding the exercises.

## Sarvam integration

- **Saaras v4:** audio-to-text for Hindi and English.
- **Sarvam 105B:** transcript-based coaching, grammar corrections and improved wording.
- **Bulbul v4 Flash:** reads feedback aloud.

Audio is temporarily processed and deleted by the backend after the request. Yaply stores transcripts and feedback only for signed-in users. Sarvam's own processing terms still apply to audio sent to its service.

## Stack

- Frontend: React, TypeScript, Vite
- Backend: Python, FastAPI
- Auth/database: Supabase Auth + PostgreSQL + RLS
- AI: Sarvam Saaras v4, Sarvam 105B, Bulbul v4 Flash

## Upgrade an existing Build 03 project

1. Back up your project or commit your current working Build 03 state.
2. Extract the Build 04 patch ZIP.
3. Run `APPLY-BUILD-04.ps1` from your existing project root. It backs up every replaced file and does not overwrite `backend/.env` or `frontend/.env.local`.
4. In Supabase SQL Editor, run `supabase/build04_auth.sql` **after** your original `supabase/schema.sql` has been applied.
5. In Supabase Dashboard → Authentication → Sign In / Providers, enable **Email** and keep **Anonymous Sign-Ins** enabled for the guest trial.
6. Keep your existing environment values. `SARVAM_ENABLE_105B=true` and `SARVAM_ENABLE_BULBUL=true` should remain enabled for full feedback.
7. Restart the backend and frontend.

## Environment files

No new secret is required. Keep the same values in `frontend/.env.local` and `backend/.env` as Build 03. Backend `SUPABASE_URL` and `SUPABASE_ANON_KEY` must match the frontend Supabase project URL and publishable/legacy anon key. Never expose the Sarvam key or Supabase secret/service-role key in the frontend.

## Run locally (Windows PowerShell)

Terminal 1:

```powershell
cd .\backend
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Terminal 2:

```powershell
cd .\frontend
npm install
npm run dev
```

Open the Vite URL, normally `http://127.0.0.1:5173`.

## Supabase account configuration

- Enable Email provider for email/password authentication.
- Keep Anonymous Sign-Ins enabled for guests.
- For development, decide whether email confirmation is enabled. If enabled, new users must confirm their email before signing in. For public launch, keep email confirmation enabled and configure the Supabase Auth Site URL and redirect URLs for the deployed domain.
- Run the Build 04 SQL migration. It updates RLS policies so anonymous JWTs cannot read or write `profiles` or `attempts`; signed-in users can access only their own rows.

## Verification checklist

- [ ] Guest trial starts without an email/password.
- [ ] Guest can record Daily Yap, Read Aloud and Let's Discuss.
- [ ] Guest attempts do not create rows in `profiles` or `attempts`.
- [ ] Email sign-up and sign-in work.
- [ ] Signed-in account creates/loads one profile.
- [ ] Daily Yap saves an attempt for signed-in users.
- [ ] Read Aloud returns transcript and recognized-word comparison.
- [ ] Let's Discuss returns transcript, grammar feedback and a better-response example when Sarvam 105B returns them.
- [ ] Pronunciation Studio works independently.
- [ ] Feedback from any activity can open Pronunciation Studio using that transcript as the practice text.
- [ ] Bulbul feedback playback still works.
- [ ] Sign out and sign in again; saved attempts remain available.
- [ ] A guest cannot read or write progress through Supabase RLS.

## Current limitations

- Pronunciation is recognition-based text alignment, not phoneme-level acoustic evaluation.
- Grammar corrections and improved responses depend on Sarvam 105B; if it is unavailable, the base transcript feedback remains, but detailed grammar corrections may be empty.
- Let's Discuss currently provides a prompt and transcript-based coaching; a live multi-turn AI conversation partner is a later build.
- Quick Think and Real Life roleplay are planned for a later build.
- Add rate limits, abuse protection, monitoring, account recovery and privacy/legal review before a public launch.

## Build history

See `BUILD-LOG.md` for the milestone history and implementation notes.
