# Yaply Build 05 — Intelligence Core

## Scope
- Keeps the Build 04 UI and CSS unchanged.
- Refactors backend AI responsibilities into replaceable services.
- Keeps `/api/transcribe` and `/api/speak` request/response compatibility.
- Adds `/api/intelligence/topics` and `/api/intelligence/discussion/next`.
- Adds bounded recent-history context for signed-in attempts only; up to eight prior transcripts are sent to Sarvam 105B to look for recurring patterns.
- Keeps guest attempts out of history context and does not persist guest data.
- Keeps raw audio in a temporary file and removes it after processing.

## Nuances and limits
- The displayed `score` is a practice indicator, not a validated communication score. Do not compare it as a psychometric measure.
- Read Aloud comparison is recognition-based alignment, not acoustic pronunciation assessment.
- Saaras transcript confidence, pronunciation, accent, prosody, vocal confidence and emotion are not inferred.
- Recurring patterns are emitted only when historical evidence is supplied. Exact evidence quotes are validated against supplied transcripts. A model-generated label is still a coaching hypothesis, not a diagnosis.
- Current UI uses one selected language for both interface and practice. The API now accepts `interface_language` separately so a future UI can separate them without another backend redesign.
- Topic generation has a 15-minute process-local cache (bounded to 128 entries). It is not shared across Render instances and is not durable.
- Discussion endpoint is stateless: the client must send the last turns each request. This avoids storing private conversation turns server-side.
- No new database migration is included. Existing Supabase schema remains unchanged.
- No new provider dependency is introduced. Sarvam is behind `SarvamProvider`; a future provider adapter can implement the same methods.
- Provider failures fall back to deterministic transcript metrics. Do not interpret fallback as full AI coaching.

## Apply
Run `APPLY-BUILD-05.ps1` with explicit `-ProjectRoot` and `-PatchRoot` arguments. The corrected installer validates Build 04 prerequisites separately from patch contents, checks SHA-256 hashes of the three replaced Build 04 source files against the supplied Build 04 archive, uses an explicit file allowlist, validates UTF-8 before copying, creates a timestamped backup with SHA-256 manifest, and rolls back copied files if installation fails. It does not touch environment files, CSS, SQL, uploads, dependency manifests or deployment configuration.

## Before release
1. Run backend syntax checks and the frontend production build.
2. Verify email login and guest login.
3. Test Hindi and English transcription with real API credentials.
4. Test malformed/empty LLM responses and provider timeouts.
5. Verify anonymous sessions never send saved-history context.
6. Verify RLS still restricts saved attempts to their owner.
7. Review Sarvam data-processing terms and publish a clear retention notice.
