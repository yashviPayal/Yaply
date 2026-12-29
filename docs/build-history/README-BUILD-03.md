# Yaply Build 03 — Supabase + Hindi/English + Daily Yap complete

This build removes the Docker/PostgreSQL dependency and uses hosted Supabase for Postgres, anonymous authentication, and Row Level Security. FastAPI remains a small private-key proxy for Saaras transcription. The browser never receives the Sarvam key or a Supabase service-role key.

## What works in this build

- Anonymous Supabase Auth session (no email/password onboarding in this MVP).
- Supabase Postgres persistence for profile, language preference, transcript, feedback, attempts and scores.
- RLS policies scope profiles and attempts to the signed-in Supabase user.
- English and Hindi interface, daily prompt and feedback.
- Sarvam 105B optional structured coaching layer: gives more specific transcript-grounded strengths, corrections and a next-step tip. If the model call fails, the app falls back to the deterministic feedback engine.
- Bulbul v4 Flash optional voice playback of the coach feedback in English or Hindi.
- 60-second audio recording, Saaras v4 batch transcription and transcript-based coaching feedback.
- Attempt history, total practice time, streak and scores are calculated from saved records.
- Audio is not retained by Yaply: it is sent to Saarvam for transcription, held in a temporary backend file during processing, and deleted after the request. Supabase stores transcript and feedback only.
- Other four activity cards are visible as planned, but intentionally not presented as complete.

## 1. Create a Supabase project

1. Create a project in the Supabase dashboard.
2. Open Authentication → Sign In / Providers (or Auth Providers) and enable **Allow anonymous sign-ins**.
3. Open SQL Editor → New query. Paste and run `supabase/schema.sql` from this package.
4. Open Project Settings → API. Copy the Project URL and the publishable key (or legacy anon key). Never use the `service_role` key in frontend or backend configuration.

Supabase anonymous users are authenticated database users, but their account is tied to the browser session. Clearing browser storage or signing out loses access to that anonymous profile. Add email/social account linking before public launch.

## 2. Configure frontend

In `frontend`, create `.env.local` from `.env.example` and fill:

```env
VITE_SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
VITE_SUPABASE_ANON_KEY=YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY
VITE_API_BASE_URL=http://127.0.0.1:8000
```

The publishable/anon key is designed for browser use. RLS is the security boundary. Do not put a service-role key here.

## 3. Configure backend

Create `backend/.env` using `backend/.env.example`:

```env
SARVAM_API_KEY=YOUR_REAL_SARVAM_API_KEY
SARVAM_MODEL=saaras:v4
SARVAM_ENABLE_105B=true
SARVAM_ENABLE_BULBUL=true
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
SUPABASE_ANON_KEY=YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

The backend validates each request's Supabase access token against Supabase Auth's `/auth/v1/user` endpoint. It does not use a database connection or service-role key.

## 4. Run on Windows PowerShell

Prerequisites: Node.js 22+ and Python 3.11 or 3.12. Docker is not needed.

### Terminal 1 — API

```powershell
cd D:\path\to\your\Yaply\backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

### Terminal 2 — frontend

```powershell
cd D:\path\to\your\Yaply\frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

## 5. Verify

- API: `http://127.0.0.1:8000/health`
- API docs: `http://127.0.0.1:8000/docs`
- Frontend: `http://127.0.0.1:5173`
- In Supabase Table Editor, confirm `profiles` and `attempts` rows appear after your first session and completed practice.

## 6. Existing project cleanup

This code no longer imports SQLAlchemy models or connects to Docker/PostgreSQL. Once Build 03 runs successfully, you can delete these unused files from the old project:

- `docker-compose.yml`
- `backend/Dockerfile`
- `frontend/Dockerfile`
- old `backend/app/db/`, `backend/app/models/`, `backend/app/api/`, and `backend/app/schemas/` folders if present and not used by any other code.

Do not delete the old project backup. Do not run `docker compose down -v`; there is no need to destroy your old database volume to switch the app to Supabase.

## Known MVP limitations

- Daily Yap is the only fully implemented activity. Read Aloud, Let's Discuss, Quick Think and Real Life are visible as coming soon.
- 105B feedback is an LLM judgement over text and should be reviewed for quality; deterministic fallback is used if the model call fails. Neither path measures pronunciation, accent, confidence, intonation or vocal delivery.
- Bulbul voice playback requires a valid voice supported for the selected language.
- Hindi feedback currently uses rule-based transcript signals; Hinglish may need its own feedback tuning.
- Anonymous sessions are not recoverable across devices/browser data resets. Account linking is a next step.
- Saaras batch processing can take longer than a short REST request and incurs API usage.
- Configure rate limits and abuse protection before a public launch.
