# Yaply Build 06 — Personalized Discussion (Build 05 upgrade)

This is an incremental upgrade for an existing Yaply Build 05 project. It does not check Build 04 hashes and does not replace the backend entry point, CSS, environment files, dependency manifests, Supabase schema, or deployment files.

## Included

- Personalized discussion topics generated from up to eight interests and eight communication goals.
- Saaras v4 transcription through the existing Build 05 recording flow.
- Sarvam 105B semantic relevance assessment for each discussion response.
- Relevant answers receive a contextual follow-up; unrelated answers receive a polite redirect.
- Grammar quality is assessed separately by the existing coach. Imperfect grammar does not itself make an answer irrelevant.
- If the relevance call fails, Yaply reports the result as unavailable (`relevant: null`) rather than guessing.
- Recent conversation context is bounded to eight turns; no new server-side conversation store or database migration is introduced.
- Existing Build 05 feedback and signed-in attempt persistence remain in use.

## Install on Windows PowerShell

Extract `Yaply-Build-06-Patch.zip` to Downloads. Then:

```powershell
cd "D:\projects\articulate-ai"
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
$PatchDir = "$env:USERPROFILE\Downloads\Yaply-Build-06-Patch"
& "$PatchDir\APPLY-BUILD-06.ps1" -ProjectRoot (Get-Location).Path -PatchRoot $PatchDir
```

The installer validates the Build 05 file structure and UTF-8 patch files, backs up every replaced file to a timestamped `build06-backup-*` directory, and rolls back copied files if installation fails. It deliberately does not require Build 04 hashes.

## Validation

Backend, from project root:

```powershell
cd .\backend
.\.venv\Scripts\Activate.ps1
python -m compileall -q app tests
python -m unittest discover -s tests -v
```

Frontend, in another terminal:

```powershell
cd D:\projects\articulate-ai\frontend
npm run build
```

The supplied backend test suite was run in the packaging environment: 15 tests passed. A complete frontend production build could not be completed in the packaging environment because dependency installation did not finish; run `npm run build` locally and treat its output as the final check.

## API

`POST /api/intelligence/discussion/respond`

Request: `prompt`, `transcript`, `turns`, `language`, `interface_language`.

Response: `relevant` (`true`, `false`, or `null` if unavailable), `relevance_available`, `reply`, `stage`, `coach_focus`, `fallback`.

## Notes

- Interest and goal inputs are currently entered in the discussion screen and are session-level; they are not added to the Supabase profile schema.
- The model's relevance judgement is semantic and can be imperfect; it is not an objective score.
- The relevance assessment and coaching feedback are separate LLM calls per recorded discussion response.
- Existing audio handling remains unchanged: audio is temporarily processed for transcription and not retained by Yaply.
