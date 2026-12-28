# Yaply

**A little yap. A lot of growth.**

Yaply is a communication-skills coach that helps people practise speaking, reading aloud, expressing opinions and improving pronunciation through short exercises and specific feedback. The product is built around a simple belief: advice to “speak more” is not enough when learners do not receive useful corrections on what they actually said.

## What Yaply offers

- **Daily Yap:** speak for up to one minute on a topic and receive transcript-grounded coaching.
- **Read Aloud:** read a passage and compare the recognized words with the reference text.
- **Let’s Discuss:** respond to a question with an opinion, reasons and examples; receive feedback on clarity, structure and language.
- **Pronunciation Studio:** practise a word, sentence or previous response using reference-text recognition comparison.
- **Actionable feedback:** strengths, specific improvements, grammar corrections, a clearer alternative response and a practical next step.
- **English and Hindi:** switch the interface language independently from the language being practised. Hindi-interface users can practise English without changing the whole interface.
- **Guest and account modes:** guests can try exercises without saving attempts; registered users can retain their transcript, feedback and progress.

## How it works

The React + TypeScript + Vite frontend records audio in the browser and sends it to the FastAPI backend. The backend verifies the Supabase session, temporarily processes the audio through Sarvam Saaras v4, and removes the temporary audio file after processing. Sarvam 105B provides transcript-based coaching and topic suggestions when enabled. Rule-based feedback and built-in topics remain available as fallbacks. Bulbul v4 Flash can read feedback aloud.

Supabase Auth manages guest and email/password sessions. Supabase Postgres stores registered-user profiles and practice attempts under row-level security policies. Guest attempts remain in browser memory and are not written to the progress tables.

## Technology

- Frontend: React, TypeScript, Vite, CSS
- Backend: Python, FastAPI, Uvicorn
- Authentication and database: Supabase Auth and PostgreSQL
- Speech-to-text: Sarvam Saaras v4
- Coaching and topic generation: Sarvam 105B
- Feedback speech: Sarvam Bulbul v4 Flash
- Deployment: Vercel (frontend), Render (backend), Supabase (auth/database)

## Build 05

Build 05 improves the mobile information hierarchy and touch targets, separates interface language from practice language, adds rolling batches of AI-generated speaking topics with a built-in fallback, and introduces consistent diagnostic error codes with friendly user-facing explanations. Shared styling and service boundaries are retained so exercises can reuse the same recording, transcription, feedback and error-handling flows.

## Important assessment boundaries

Yaply's feedback is grounded in the recognized transcript. It can comment on wording, grammar, clarity, structure, relevance and reasoning. Saaras v4 is a speech-recognition service, not a phoneme-level acoustic evaluator. Read Aloud and Pronunciation Studio compare the reference text with recognized words; they do not claim to measure accent, intonation or precise phoneme quality. A live streaming transcription experience is not currently claimed: Saaras v4 is used through its asynchronous speech-to-text job workflow.

## Configuration

Frontend environment variables:

```env
VITE_SUPABASE_URL=https://YOUR_PROJECT.supabase.co
VITE_SUPABASE_ANON_KEY=YOUR_SUPABASE_ANON_KEY
VITE_API_BASE_URL=https://YOUR_RENDER_BACKEND_URL
```

Backend environment variables:

```env
SARVAM_API_KEY=YOUR_SARVAM_API_KEY
SARVAM_MODEL=saaras:v4
SARVAM_ENABLE_105B=true
SARVAM_ENABLE_BULBUL=true
SUPABASE_URL=https://YOUR_PROJECT.supabase.co
SUPABASE_ANON_KEY=YOUR_SUPABASE_ANON_KEY
ALLOWED_ORIGINS=https://YOUR_VERCEL_DOMAIN
```

Enable Email and Anonymous Sign-Ins in Supabase Auth. Build 04's `supabase/build04_auth.sql` migration remains required if it has not already been applied. Build 05 does not introduce a database migration.

## Local development

Run the backend from the `backend` directory:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Run the frontend from the `frontend` directory:

```powershell
npm install
npm run dev
```

## Product direction

Yaply is intended to become a practical communication coach rather than a grammar-drill app. Future work can deepen the practice pathways, add richer progress insights, and introduce genuinely streaming speech feedback when supported by the selected speech provider. Provider integrations should remain replaceable behind the existing API boundary.
