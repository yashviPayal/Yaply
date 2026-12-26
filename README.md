# Yaply

**A little yap. A lot of growth.**

Yaply is a communication-skills coach that helps people practise speaking and expressing ideas through short, repeatable exercises and specific feedback. The current MVP supports English and Hindi and focuses on the **Daily Yap** activity.

## Current MVP

- Anonymous Supabase sign-in.
- English and Hindi interface and Daily Yap prompts.
- Up to 60 seconds of microphone recording.
- Sarvam Saaras v4 speech-to-text transcription.
- Transcript-based coaching feedback, with optional Sarvam 105B feedback enhancement.
- Optional Bulbul v4 playback of written feedback.
- Supabase persistence for profile, transcript, feedback, score and practice history.
- Row Level Security (RLS) policies to keep each user's records private.

**In progress:** Read Aloud, Let's Discuss, Quick Think and Real Life scenarios are visible in the product but are not implemented in this MVP yet.

## How it works

```text
React + Vite frontend
  ├── Supabase Auth (anonymous session)
  ├── Supabase database (profile and attempts, protected by RLS)
  └── FastAPI backend
        ├── verifies the Supabase access token
        ├── temporarily receives the audio recording
        ├── sends audio to Sarvam Saaras for transcription
        ├── optionally sends transcript text to Sarvam 105B for feedback
        └── optionally uses Sarvam Bulbul for feedback audio
```

Yaply does not save raw audio in its database or persistent backend storage. The backend temporarily writes the upload for processing and deletes that temporary file after the request. The transcript and feedback are saved as an attempt. Audio is sent to Sarvam, so Sarvam's own processing and retention terms also apply.

## Tech stack

- Frontend: React, TypeScript, Vite
- Backend: Python, FastAPI
- Authentication and database: Supabase Auth and PostgreSQL
- Speech and language services: Sarvam Saaras, optional Sarvam 105B and Bulbul

## Requirements

- Node.js 22 or newer
- Python 3.11 or 3.12 recommended
- A Supabase project
- A Sarvam API key

Docker and a local PostgreSQL installation are not required for this version.

## Setup

### 1. Clone the repository

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Yaply
```

If you already have the project locally, open PowerShell in the project root (the folder containing `backend`, `frontend` and `supabase`).

### 2. Configure Supabase

1. Create a Supabase project.
2. In Authentication settings, enable **Anonymous Sign-Ins**.
3. Open SQL Editor and run the complete `supabase/schema.sql` file.
4. Open Project Settings → API and copy the Project URL and publishable key (or legacy anon key).

Do not use a Supabase `service_role` key in the frontend or in these environment files.

### 3. Configure the frontend

In PowerShell from the project root:

```powershell
Copy-Item .\frontend\.env.example .\frontend\.env.local
notepad .\frontend\.env.local
```

Set the real values:

```env
VITE_SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co
VITE_SUPABASE_ANON_KEY=YOUR_SUPABASE_PUBLISHABLE_OR_LEGACY_ANON_KEY
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### 4. Configure the backend

```powershell
Copy-Item .\backend\.env.example .\backend\.env
notepad .\backend\.env
```

Set `SARVAM_API_KEY`, `SUPABASE_URL` and `SUPABASE_ANON_KEY`. The backend Supabase URL and key must refer to the **same project** and use the same publishable/anon key as the frontend. Keep `backend/.env` private.

### 5. Install and run the backend

Open PowerShell Terminal 1 in the project root:

```powershell
cd .\backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

If you use Python 3.11, replace `py -3.12` with `py -3.11`. Keep this terminal running.

### 6. Install and run the frontend

Open PowerShell Terminal 2 in the project root:

```powershell
cd .\frontend
npm install
npm run dev
```

Open the local URL printed by Vite, normally `http://127.0.0.1:5173`.

## Verify the setup

- Backend health: `http://127.0.0.1:8000/health`
- Backend API docs: `http://127.0.0.1:8000/docs`
- Frontend: `http://127.0.0.1:5173`
- The app should create an anonymous Supabase session and a profile row.
- Record a short Daily Yap. A successful attempt should show a transcript and feedback and create a row in Supabase `attempts`.

If transcription reports a session verification problem, check that `backend/.env` contains the same `SUPABASE_URL` and `SUPABASE_ANON_KEY` as `frontend/.env.local`, then restart the backend. The backend terminal now logs the Supabase HTTP status or network exception without logging the user's access token or API key.

## Environment files and Git safety

- `frontend/.env.local` contains the frontend Supabase URL/key and is ignored by Git.
- `backend/.env` contains the Sarvam API key and backend Supabase configuration and is ignored by Git.
- `.env.example` files contain placeholders only and are safe to commit.
- Never commit Sarvam API keys, Supabase secret/service-role keys, access tokens, database passwords or real `.env` files.

If a secret was committed to Git at any point, deleting the file in a later commit does not remove it from Git history. Rotate that key in its provider dashboard.

## Current limitations and next steps

- Daily Yap is the only fully implemented activity; the other four activities are planned/in progress.
- Feedback is primarily transcript-based. It does not yet evaluate acoustic pronunciation, accent, intonation, confidence or vocal delivery.
- Hindi feedback needs further tuning for natural phrasing and Hinglish.
- Anonymous sessions are browser-specific. Clearing browser data or signing out can make an anonymous profile inaccessible; account linking should be added before public launch.
- Add rate limits, abuse protection, monitoring and clear privacy disclosures before a public release.

## License

Add a license before accepting external contributions or distributing the project.
