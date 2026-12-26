import { createClient, type User as AuthUser } from '@supabase/supabase-js'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL as string
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY as string
const apiBase = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')

if (!supabaseUrl || !supabaseAnonKey) {
  throw new Error('Supabase is not configured. Add VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY to frontend/.env.local.')
}

export const supabase = createClient(supabaseUrl, supabaseAnonKey, {
  auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true },
})

export type Language = 'en' | 'hi'
export type Profile = { id: string; display_name: string; preferred_language: Language }
export type Feedback = {
  score: number
  summary: string
  metrics: { word_count: number; words_per_minute: number; filler_count: number; vocabulary_variety_percent: number }
  strengths: string[]
  improvements: string[]
  next_tip: string
  assessment_scope: string
  language: Language
  prompt: string
}
export type Attempt = {
  id: string
  user_id: string
  activity: string
  language: Language
  prompt: string
  transcript: string
  duration_seconds: number
  score: number
  feedback: Feedback
  created_at: string
}
export type TranscriptionResult = { transcript: string; feedback: Feedback; user_id: string }

export async function ensureSession(): Promise<AuthUser> {
  const { data: { session }, error: sessionError } = await supabase.auth.getSession()
  if (sessionError) throw sessionError
  if (session?.user) return session.user
  const { data, error } = await supabase.auth.signInAnonymously()
  if (error) throw new Error(`Could not start your private Yaply session: ${error.message}. Enable Anonymous Sign-Ins in Supabase Authentication settings.`)
  if (!data.user) throw new Error('Supabase did not return a user session.')
  return data.user
}

export async function loadProfile(user: AuthUser): Promise<Profile> {
  const { data, error } = await supabase.from('profiles').select('*').eq('id', user.id).maybeSingle()
  if (error) throw error
  if (data) return data as Profile
  const profile = { id: user.id, display_name: 'Yaply User', preferred_language: 'en' as Language }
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

export async function transcribeAudio(blob: Blob, duration: number, language: Language, prompt: string): Promise<TranscriptionResult> {
  const { data: { session }, error: sessionError } = await supabase.auth.getSession()
  if (sessionError || !session) throw new Error('Your Yaply session expired. Refresh the page and try again.')
  const form = new FormData()
  const extension = blob.type.includes('ogg') ? 'ogg' : blob.type.includes('mp4') ? 'm4a' : 'webm'
  form.append('audio', blob, `yaply-${Date.now()}.${extension}`)
  form.append('duration_seconds', String(Math.max(1, Math.round(duration))))
  form.append('language', language)
  form.append('prompt', prompt)
  const response = await fetch(`${apiBase}/api/transcribe`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${session.access_token}` },
    body: form,
  })
  if (!response.ok) {
    const payload = await response.json().catch(() => ({})) as { detail?: string }
    throw new Error(payload.detail || `Transcription failed (${response.status}).`)
  }
  return response.json() as Promise<TranscriptionResult>
}

export async function saveAttempt(userId: string, language: Language, prompt: string, duration: number, result: TranscriptionResult): Promise<Attempt> {
  const row = {
    user_id: userId,
    activity: 'daily-yap',
    language,
    prompt,
    transcript: result.transcript,
    duration_seconds: Math.max(1, Math.round(duration)),
    score: result.feedback.score,
    feedback: result.feedback,
  }
  const { data, error } = await supabase.from('attempts').insert(row).select('*').single()
  if (error) throw error
  return data as Attempt
}

export async function speakFeedback(text: string, language: Language): Promise<string> {
  const { data: { session }, error: sessionError } = await supabase.auth.getSession()
  if (sessionError || !session) throw new Error('Your Yaply session expired. Refresh the page and try again.')
  const response = await fetch(`${apiBase}/api/speak`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${session.access_token}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, language }),
  })
  if (!response.ok) {
    const payload = await response.json().catch(() => ({})) as { detail?: string }
    throw new Error(payload.detail || `Voice feedback failed (${response.status}).`)
  }
  const payload = await response.json() as { audio_base64: string }
  return payload.audio_base64
}
