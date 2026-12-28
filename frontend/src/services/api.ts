import { createClient, type User as AuthUser } from '@supabase/supabase-js'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL as string
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY as string
const apiBase = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')

if (!supabaseUrl || !supabaseAnonKey) throw new Error('Supabase is not configured. Set frontend/.env.local.')

export const supabase = createClient(supabaseUrl, supabaseAnonKey, { auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true } })
export type Language = 'en' | 'hi'
export type Activity = 'daily-yap' | 'read-aloud' | 'lets-discuss' | 'pronunciation'
export type Profile = { id: string; display_name: string; preferred_language: Language }
export type PronunciationResult = { reference_word_count: number; recognized_word_count: number; accuracy_percent: number; missed_words: string[]; different_or_extra_words: string[]; assessment_scope: string }
export type GrammarCorrection = { original: string; correction: string; explanation: string }
export type Feedback = {
  score: number; summary: string; metrics: { word_count: number; words_per_minute: number; filler_count: number; vocabulary_variety_percent: number }
  strengths: string[]; improvements: string[]; next_tip: string; assessment_scope: string; language: Language; prompt: string
  grammar_corrections?: GrammarCorrection[]; better_response?: string; pronunciation?: PronunciationResult; feedback_source?: string; activity?: Activity
}
export type Attempt = { id: string; user_id: string; activity: Activity; language: Language; prompt: string; transcript: string; duration_seconds: number; score: number; feedback: Feedback; created_at: string }
export type TranscriptionResult = { transcript: string; feedback: Feedback; user_id: string }
export type TopicResult = { topics: string[]; source: 'sarvam-105b' | 'fallback' }

export class YaplyApiError extends Error {
  code: string
  status: number
  constructor(message: string, code: string, status: number) { super(message); this.name = 'YaplyApiError'; this.code = code; this.status = status }
}

function errorCode(status: number): string {
  if (status === 401) return 'AUTH-401'
  if (status === 403) return 'ACCESS-403'
  if (status === 413) return 'AUDIO-413'
  if (status === 422) return 'INPUT-422'
  if (status === 429) return 'RATE-429'
  if (status === 502) return 'AI-502'
  if (status === 503) return 'SERVICE-503'
  if (status === 504) return 'TIMEOUT-504'
  if (status >= 500) return 'SERVER-500'
  return `REQUEST-${status}`
}

async function readApiError(response: Response, fallback: string): Promise<YaplyApiError> {
  const payload = await response.json().catch(() => ({})) as { detail?: string; message?: string; code?: string }
  return new YaplyApiError(payload.detail || payload.message || fallback, payload.code || errorCode(response.status), response.status)
}

async function safeFetch(input: RequestInfo | URL, init: RequestInit, action: string): Promise<Response> {
  try { return await fetch(input, init) }
  catch { throw new YaplyApiError(`Yaply could not reach the backend while ${action}. Check the Render service URL, service health and ALLOWED_ORIGINS CORS setting.`, 'NETWORK-001', 0) }
}

export async function getCurrentUser(): Promise<AuthUser | null> {
  const { data, error } = await supabase.auth.getUser()
  if (error && error.message.toLowerCase().includes('session')) return null
  if (error) throw error
  return data.user
}

export async function startGuestSession(): Promise<AuthUser> {
  const { data: { session } } = await supabase.auth.getSession()
  if (session?.user?.is_anonymous) return session.user
  const { data, error } = await supabase.auth.signInAnonymously()
  if (error) throw new Error(`Guest mode is unavailable: ${error.message}. Enable Anonymous Sign-Ins in Supabase.`)
  if (!data.user) throw new Error('Supabase did not return a guest session.')
  return data.user
}

export async function signIn(email: string, password: string): Promise<AuthUser> {
  const { data, error } = await supabase.auth.signInWithPassword({ email: email.trim(), password })
  if (error) throw error
  if (!data.user) throw new Error('Sign-in did not return a user.')
  return data.user
}

export async function signUp(email: string, password: string): Promise<{ user: AuthUser | null; needsConfirmation: boolean }> {
  const { data, error } = await supabase.auth.signUp({ email: email.trim(), password })
  if (error) throw error
  return { user: data.user, needsConfirmation: !data.session }
}

export async function signOut(): Promise<void> {
  const { error } = await supabase.auth.signOut()
  if (error) throw error
}

export async function loadProfile(user: AuthUser): Promise<Profile> {
  const { data, error } = await supabase.from('profiles').select('*').eq('id', user.id).maybeSingle()
  if (error) throw error
  if (data) return data as Profile
  const profile = { id: user.id, display_name: user.user_metadata?.display_name || 'Yaply User', preferred_language: 'en' as Language }
  const { data: created, error: insertError } = await supabase.from('profiles').insert(profile).select('*').single()
  if (insertError) throw insertError
  return created as Profile
}

export async function saveProfile(userId: string, displayName: string, language: Language): Promise<Profile> {
  const { data, error } = await supabase.from('profiles').upsert({ id: userId, display_name: displayName.trim(), preferred_language: language, updated_at: new Date().toISOString() }).select('*').single()
  if (error) throw error
  return data as Profile
}

export async function loadAttempts(userId: string): Promise<Attempt[]> {
  const { data, error } = await supabase.from('attempts').select('*').eq('user_id', userId).order('created_at', { ascending: false }).limit(100)
  if (error) throw error
  return (data || []) as Attempt[]
}

export async function transcribeAudio(blob: Blob, duration: number, language: Language, prompt: string, activity: Activity, referenceText = ''): Promise<TranscriptionResult> {
  const { data: { session }, error: sessionError } = await supabase.auth.getSession()
  if (sessionError || !session) throw new Error('Your Yaply session expired. Please start again.')
  const form = new FormData()
  const extension = blob.type.includes('ogg') ? 'ogg' : blob.type.includes('mp4') ? 'm4a' : 'webm'
  form.append('audio', blob, `yaply-${Date.now()}.${extension}`)
  form.append('duration_seconds', String(Math.max(1, Math.round(duration))))
  form.append('language', language); form.append('prompt', prompt); form.append('activity', activity); form.append('reference_text', referenceText)
  const response = await safeFetch(`${apiBase}/api/transcribe`, { method: 'POST', headers: { Authorization: `Bearer ${session.access_token}` }, body: form }, 'uploading your recording')
  if (!response.ok) throw await readApiError(response, `Transcription failed (${response.status}).`)
  return response.json() as Promise<TranscriptionResult>
}

export async function saveAttempt(userId: string, language: Language, prompt: string, duration: number, result: TranscriptionResult, activity: Activity): Promise<Attempt> {
  const row = { user_id: userId, activity, language, prompt, transcript: result.transcript, duration_seconds: Math.max(1, Math.round(duration)), score: result.feedback.score, feedback: result.feedback }
  const { data, error } = await supabase.from('attempts').insert(row).select('*').single()
  if (error) throw error
  return data as Attempt
}

export async function speakFeedback(text: string, language: Language): Promise<string> {
  const { data: { session }, error: sessionError } = await supabase.auth.getSession()
  if (sessionError || !session) throw new Error('Your Yaply session expired. Please try again.')
  const response = await safeFetch(`${apiBase}/api/speak`, { method: 'POST', headers: { Authorization: `Bearer ${session.access_token}`, 'Content-Type': 'application/json' }, body: JSON.stringify({ text, language }) }, 'generating audio feedback')
  if (!response.ok) throw await readApiError(response, `Voice feedback failed (${response.status}).`)
  const payload = await response.json() as { audio_base64: string }
  return payload.audio_base64
}


export async function getTopicIdeas(language: Language, activity: 'daily-yap' | 'lets-discuss'): Promise<TopicResult> {
  const { data: { session }, error: sessionError } = await supabase.auth.getSession()
  if (sessionError || !session) throw new YaplyApiError('Your Yaply session expired. Please sign in again.', 'AUTH-401', 401)
  const response = await safeFetch(`${apiBase}/api/topics`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${session.access_token}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ language, activity }),
  }, 'loading speaking topics')
  if (!response.ok) throw await readApiError(response, `Topic generation failed (${response.status}).`)
  return response.json() as Promise<TopicResult>
}
