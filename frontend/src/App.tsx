import { useEffect, useMemo, useRef, useState } from 'react'
import './App.css'
import { ensureSession, loadAttempts, loadProfile, saveAttempt, saveProfile, speakFeedback, transcribeAudio } from './services/api'
import type { Attempt, Feedback, Language, Profile } from './services/api'

const copy = {
  en: {
    greeting: 'Ready to find your voice?', sub: 'A little practice goes a long way.', daily: "TODAY'S DAILY YAP", start: 'Start your 60-second practice', promptLabel: 'YOUR TOPIC', prompt: 'If you could instantly become great at one skill, what would it be and why? Share one reason and a real example.', startButton: 'Start speaking', finish: 'Finish recording', analyse: 'Get my feedback', retry: 'Try again', transcribing: 'Listening to your yap…', home: 'Home', practice: 'Practice', progress: 'Progress', profile: 'You', exercises: 'Your practice playground', exercisesSub: 'Different ways to become a clearer communicator.', completed: 'sessions completed', minutes: 'minutes practised', points: 'Yap points', streak: 'day streak', feedback: 'Here is what we noticed', strengths: 'What went well', improvements: 'What to improve', transcript: 'Your transcript', next: 'Try this next', scope: 'Feedback is based on your transcript and duration. Pronunciation and vocal delivery are not scored.', name: 'What should we call you?', save: 'Save profile', saved: 'Profile saved.', language: 'Practice language', working: 'Working', coming: 'Coming soon', dailyTitle: 'The Daily Yap', dailyDesc: 'Speak for a minute on a fresh topic.', readTitle: 'Read Aloud', readDesc: 'Bring a short passage to life.', discussTitle: "Let's Discuss", discussDesc: 'Explore an idea with a conversation partner.', quickTitle: 'Quick Think', quickDesc: 'Answer unexpected questions on the spot.', realTitle: 'Real Life', realDesc: 'Rehearse interviews and everyday moments.', loading: 'Getting your Yaply space ready…', empty: 'Your first practice will appear here.', error: 'Something went wrong', recordingHint: 'Speak naturally. Stop whenever you are ready.', permission: 'Allow microphone access in your browser and try again.', noAudio: 'Your browser does not support audio recording. Use the latest Chrome or Edge.', languageNote: 'You can practise in English or Hindi. Saaras detects the spoken language; choose the language you want feedback in.'
  },
  hi: {
    greeting: 'अपनी बात कहने के लिए तैयार हैं?', sub: 'रोज़ थोड़ी-सी प्रैक्टिस, बड़ा बदलाव।', daily: 'आज का डेली यैप', start: '60 सेकंड की प्रैक्टिस शुरू करें', promptLabel: 'आज का विषय', prompt: 'अगर आप किसी एक हुनर में तुरंत माहिर बन सकते, तो वह कौन-सा होता और क्यों? एक कारण और असली उदाहरण के साथ बताइए।', startButton: 'बोलना शुरू करें', finish: 'रिकॉर्डिंग पूरी करें', analyse: 'मेरा फीडबैक देखें', retry: 'फिर से कोशिश करें', transcribing: 'आपकी बात सुनी जा रही है…', home: 'होम', practice: 'प्रैक्टिस', progress: 'प्रगति', profile: 'आप', exercises: 'आपकी प्रैक्टिस की दुनिया', exercisesSub: 'बेहतर कम्युनिकेशन के अलग-अलग तरीके।', completed: 'सेशन पूरे', minutes: 'मिनट प्रैक्टिस', points: 'यैप पॉइंट्स', streak: 'दिन की स्ट्रीक', feedback: 'आपकी बात पर हमारा फीडबैक', strengths: 'क्या अच्छा रहा', improvements: 'क्या बेहतर कर सकते हैं', transcript: 'आपकी ट्रांसक्रिप्ट', next: 'अगली बार यह आज़माएं', scope: 'यह फीडबैक ट्रांसक्रिप्ट और अवधि पर आधारित है। उच्चारण और आवाज़ की डिलीवरी को स्कोर नहीं किया गया है।', name: 'हम आपको किस नाम से बुलाएं?', save: 'प्रोफ़ाइल सेव करें', saved: 'प्रोफ़ाइल सेव हो गई।', language: 'प्रैक्टिस की भाषा', working: 'काम कर रहा है', coming: 'जल्द आ रहा है', dailyTitle: 'डेली यैप', dailyDesc: 'हर दिन एक नए विषय पर एक मिनट बोलें।', readTitle: 'रीड अलाउड', readDesc: 'एक छोटे पैराग्राफ को आवाज़ दें।', discussTitle: 'चर्चा करें', discussDesc: 'किसी विषय पर बातचीत के साथ विचार रखें।', quickTitle: 'झटपट जवाब', quickDesc: 'अचानक पूछे गए सवालों के जवाब दें।', realTitle: 'असली ज़िंदगी', realDesc: 'इंटरव्यू और रोज़मर्रा की बातचीत का अभ्यास।', loading: 'आपकी Yaply जगह तैयार हो रही है…', empty: 'आपकी पहली प्रैक्टिस यहां दिखेगी।', error: 'कुछ गड़बड़ हुई', recordingHint: 'स्वाभाविक रूप से बोलें। जब चाहें रिकॉर्डिंग रोक दें।', permission: 'ब्राउज़र में माइक्रोफ़ोन की अनुमति दें और फिर कोशिश करें।', noAudio: 'आपका ब्राउज़र ऑडियो रिकॉर्डिंग सपोर्ट नहीं करता। Chrome या Edge इस्तेमाल करें।', languageNote: 'आप हिंदी या अंग्रेज़ी में अभ्यास कर सकते हैं। Saaras बोली गई भाषा पहचानता है; फीडबैक की भाषा चुनें।'
  }
}

const prompts: Record<Language, string> = {
  en: copy.en.prompt,
  hi: copy.hi.prompt,
}

function streakCount(attempts: Attempt[]) {
  const days = new Set(attempts.map((a) => new Date(a.created_at).toLocaleDateString('en-CA')))
  const cursor = new Date()
  if (!days.has(cursor.toLocaleDateString('en-CA'))) cursor.setDate(cursor.getDate() - 1)
  let count = 0
  while (days.has(cursor.toLocaleDateString('en-CA'))) { count += 1; cursor.setDate(cursor.getDate() - 1) }
  return count
}

function App() {
  const [language, setLanguage] = useState<Language>('en')
  const t = copy[language]
  const [tab, setTab] = useState<'home' | 'practice' | 'progress' | 'profile'>('home')
  const [profile, setProfile] = useState<Profile | null>(null)
  const [attempts, setAttempts] = useState<Attempt[]>([])
  const [busy, setBusy] = useState(true)
  const [error, setError] = useState('')
  const [recording, setRecording] = useState(false)
  const [seconds, setSeconds] = useState(0)
  const [blob, setBlob] = useState<Blob | null>(null)
  const [result, setResult] = useState<Attempt | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [displayName, setDisplayName] = useState('')
  const [notice, setNotice] = useState('')
  const [userId, setUserId] = useState('')
  const recorder = useRef<MediaRecorder | null>(null)
  const stream = useRef<MediaStream | null>(null)
  const chunks = useRef<Blob[]>([])

  useEffect(() => {
    let active = true
    ;(async () => {
      try {
        const user = await ensureSession()
        const [p, rows] = await Promise.all([loadProfile(user), loadAttempts(user.id)])
        if (!active) return
        setUserId(user.id); setProfile(p); setDisplayName(p.display_name); setLanguage(p.preferred_language || 'en'); setAttempts(rows)
      } catch (e) { if (active) setError(e instanceof Error ? e.message : 'Could not connect to Supabase.') }
      finally { if (active) setBusy(false) }
    })()
    return () => { active = false; stream.current?.getTracks().forEach((track) => track.stop()) }
  }, [])

  useEffect(() => {
    if (!recording) return
    const timer = window.setInterval(() => setSeconds((value) => {
      if (value >= 59) { if (recorder.current?.state === 'recording') recorder.current.stop(); setRecording(false); return 60 }
      return value + 1
    }), 1000)
    return () => window.clearInterval(timer)
  }, [recording])

  const streak = useMemo(() => streakCount(attempts), [attempts])
  const minutes = Math.round(attempts.reduce((sum, a) => sum + a.duration_seconds, 0) / 60)

  async function startRecording() {
    setError('')
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === 'undefined') { setError(t.noAudio); return }
    try {
      const media = await navigator.mediaDevices.getUserMedia({ audio: true })
      stream.current = media; chunks.current = []; setBlob(null); setResult(null); setSeconds(0)
      const type = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4'].find((x) => MediaRecorder.isTypeSupported(x))
      const instance = type ? new MediaRecorder(media, { mimeType: type }) : new MediaRecorder(media)
      recorder.current = instance
      instance.ondataavailable = (event) => { if (event.data.size) chunks.current.push(event.data) }
      instance.onstop = () => { setBlob(new Blob(chunks.current, { type: instance.mimeType || 'audio/webm' })); media.getTracks().forEach((track) => track.stop()); stream.current = null }
      instance.start(); setRecording(true)
    } catch { setError(t.permission) }
  }

  function stopRecording() {
    if (recorder.current?.state === 'recording') recorder.current.stop()
    setRecording(false)
  }

  async function submitRecording() {
    if (!blob || !userId) return
    setSubmitting(true); setError('')
    try {
      const transcriptResult = await transcribeAudio(blob, seconds, language, prompts[language])
      const saved = await saveAttempt(userId, language, prompts[language], seconds, transcriptResult)
      setResult(saved); setAttempts((old) => [saved, ...old])
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not process this recording.') }
    finally { setSubmitting(false) }
  }

  async function updateLanguage(next: Language) {
    setLanguage(next)
    if (profile) {
      try { const updated = await saveProfile(profile.id, profile.display_name, next); setProfile(updated) }
      catch (e) { setError(e instanceof Error ? e.message : 'Could not save language preference.') }
    }
  }

  async function updateName() {
    if (!profile || !displayName.trim()) return
    try { const updated = await saveProfile(profile.id, displayName, language); setProfile(updated); setNotice(t.saved) }
    catch (e) { setNotice(e instanceof Error ? e.message : 'Could not save profile.') }
  }

  function resetPractice() { if (recorder.current?.state === 'recording') recorder.current.stop(); stream.current?.getTracks().forEach((track) => track.stop()); setRecording(false); setSeconds(0); setBlob(null); setResult(null); setError('') }

  if (busy) return <div className="loading"><div className="logo-mark">y.</div><p>{t.loading}</p></div>
  if (error && !profile) return <div className="loading"><div className="logo-mark">y.</div><h2>{t.error}</h2><p>{error}</p><small>Check your Supabase URL, anon key, SQL setup and anonymous sign-in setting.</small></div>

  const activities = [
    { icon: '🎙️', title: t.dailyTitle, desc: t.dailyDesc, active: true, tag: t.working },
    { icon: '📖', title: t.readTitle, desc: t.readDesc, active: false, tag: t.coming },
    { icon: '💬', title: t.discussTitle, desc: t.discussDesc, active: false, tag: t.coming },
    { icon: '⚡', title: t.quickTitle, desc: t.quickDesc, active: false, tag: t.coming },
    { icon: '🌍', title: t.realTitle, desc: t.realDesc, active: false, tag: t.coming },
  ]

  return <div className="app-shell">
    <header className="topbar">
      <button className="brand" onClick={() => { setTab('home'); resetPractice() }}><span className="logo-mark">y.</span><span>yaply<span className="brand-dot">.</span></span></button>
      <div className="top-actions"><div className="language-toggle" aria-label="Practice language"><button className={language === 'en' ? 'selected' : ''} onClick={() => void updateLanguage('en')}>EN</button><button className={language === 'hi' ? 'selected' : ''} onClick={() => void updateLanguage('hi')}>हि</button></div><div className="streak">🔥 {streak} <span>{t.streak}</span></div><button className="avatar" onClick={() => setTab('profile')}>{(profile?.display_name || 'Y').slice(0, 1).toUpperCase()}</button></div>
    </header>
    <main className="main-content">
      {tab === 'home' && <>
        <section className="welcome"><div><span className="eyebrow">A LITTLE YAP. A LOT OF GROWTH.</span><h1>{t.greeting}</h1><p>{t.sub}</p></div><div className="welcome-art">🗣️</div></section>
        <section className="daily-card"><div className="daily-top"><span>✦ {t.daily}</span><span>60 SEC</span></div><div className="daily-body"><div><h2>{t.start}</h2><p>{prompts[language]}</p><button className="primary" onClick={() => setTab('practice')}>{t.startButton} <span>→</span></button></div><div className="daily-emoji">🎤</div></div></section>
        <section className="stats"><div><strong>{streak}</strong><span>🔥 {t.streak}</span></div><div><strong>{attempts.length}</strong><span>✨ {t.completed}</span></div><div><strong>{minutes}</strong><span>⏱ {t.minutes}</span></div><div><strong>{attempts.reduce((sum, a) => sum + a.score, 0)}</strong><span>⭐ {t.points}</span></div></section>
        <section className="section-head"><div><span className="eyebrow">FIND YOUR FLOW</span><h2>{t.exercises}</h2><p>{t.exercisesSub}</p></div><button className="text-button" onClick={() => setTab('practice')}>{t.practice} →</button></section>
        <div className="activity-grid">{activities.map((a) => <button key={a.title} disabled={!a.active} className={`activity-card ${a.active ? 'is-active' : 'is-coming'}`} onClick={() => setTab('practice')}><span className="activity-icon">{a.icon}</span><span className="activity-tag">{a.tag}</span><strong>{a.title}</strong><small>{a.desc}</small></button>)}</div>
        <section className="history"><div className="section-head"><div><span className="eyebrow">YOUR JOURNEY</span><h2>Recent practice</h2></div></div>{attempts.length ? attempts.slice(0, 4).map((a) => <div className="history-row" key={a.id}><span>🎙️</span><div><strong>{a.language === 'hi' ? 'डेली यैप' : 'Daily Yap'}</strong><small>{new Date(a.created_at).toLocaleString()}</small></div><b>{a.score}/100</b></div>) : <p className="empty">{t.empty}</p>}</section>
      </>}
      {tab === 'practice' && <section className="practice-page"><button className="back" onClick={() => { resetPractice(); setTab('home') }}>← {t.home}</button><div className="section-head"><div><span className="eyebrow">60-SECOND CHALLENGE</span><h1>{t.dailyTitle}</h1><p>{t.languageNote}</p></div></div><div className="prompt-box"><span className="eyebrow">{t.promptLabel}</span><h2>{prompts[language]}</h2></div><div className="recorder-card"><div className="timer">{String(Math.floor(seconds / 60)).padStart(2, '0')}:{String(seconds % 60).padStart(2, '0')} <small>/ 01:00</small></div><div className={`mic-orb ${recording ? 'recording' : ''}`}>{recording ? '🔴' : blob ? '✓' : '🎙️'}</div><h3>{recording ? t.recordingHint : blob ? 'Recording ready!' : 'Your turn. No pressure.'}</h3><p>English / हिंदी · Saaras speech recognition</p><div className="record-actions">{!recording && !blob && <button className="primary" onClick={() => void startRecording()}>{t.startButton}</button>}{recording && <button className="primary stop" onClick={stopRecording}>{t.finish}</button>}{blob && !result && <button className="primary" disabled={submitting} onClick={() => void submitRecording()}>{submitting ? t.transcribing : t.analyse}</button>}{blob && <button className="secondary" onClick={resetPractice}>{t.retry}</button>}</div>{submitting && <p className="processing">Saaras is transcribing your recording. Longer clips may take a little time.</p>}{error && <div className="error-box">{error}</div>}<small className="privacy">🔒 Audio is sent to Saarvam for transcription, processed temporarily by Yaply, and not saved. Only your transcript and feedback are stored in Supabase.</small></div>{result && <FeedbackView attempt={result} language={language} t={t}/>}</section>}
      {tab === 'progress' && <section className="simple-page"><span className="eyebrow">YOUR JOURNEY</span><h1>{t.progress}</h1><div className="stats large"><div><strong>{streak}</strong><span>🔥 {t.streak}</span></div><div><strong>{attempts.length}</strong><span>✨ {t.completed}</span></div><div><strong>{minutes}</strong><span>⏱ {t.minutes}</span></div><div><strong>{Math.round(attempts.reduce((s, a) => s + a.score, 0) / Math.max(1, attempts.length))}</strong><span>⭐ Average score</span></div></div><div className="history">{attempts.length ? attempts.map((a) => <div className="history-row" key={a.id}><span>{a.language === 'hi' ? '🇮🇳' : '🇬🇧'}</span><div><strong>{a.score}/100 · {a.language === 'hi' ? 'हिंदी' : 'English'}</strong><small>{new Date(a.created_at).toLocaleString()}</small></div><b>{a.duration_seconds}s</b></div>) : <p className="empty">{t.empty}</p>}</div></section>}
      {tab === 'profile' && <section className="simple-page profile-page"><span className="eyebrow">YOUR LITTLE CORNER</span><h1>{t.profile}</h1><div className="profile-card"><div className="profile-avatar">{(displayName || 'Y').slice(0, 1).toUpperCase()}</div><h2>{displayName || 'Yaply User'}</h2><p>Anonymous private session · No password required for this MVP</p><label>{t.name}</label><input value={displayName} maxLength={60} onChange={(e) => setDisplayName(e.target.value)}/><button className="primary" onClick={() => void updateName()}>{t.save}</button>{notice && <small className="notice">{notice}</small>}<label>{t.language}</label><div className="language-toggle wide"><button className={language === 'en' ? 'selected' : ''} onClick={() => void updateLanguage('en')}>English</button><button className={language === 'hi' ? 'selected' : ''} onClick={() => void updateLanguage('hi')}>हिन्दी</button></div></div></section>}
    </main>
    <nav className="bottom-nav">{([['home', '⌂', t.home], ['practice', '◉', t.practice], ['progress', '↗', t.progress], ['profile', '○', t.profile]] as const).map(([id, icon, label]) => <button key={id} className={tab === id ? 'active' : ''} onClick={() => { resetPractice(); setTab(id) }}><span>{icon}</span>{label}</button>)}</nav>
  </div>
}

function FeedbackView({ attempt, language, t }: { attempt: Attempt; language: Language; t: typeof copy.en }) {
  const feedback = attempt.feedback as Feedback
  const [speaking, setSpeaking] = useState(false)
  const [voiceError, setVoiceError] = useState('')
  async function playFeedback() {
    setSpeaking(true); setVoiceError('')
    try { const encoded = await speakFeedback(`${feedback.summary}. ${feedback.strengths.join('. ')}. ${feedback.improvements.join('. ')}. ${feedback.next_tip}`, language); const audio = new Audio(`data:audio/wav;base64,${encoded}`); await audio.play() }
    catch (e) { setVoiceError(e instanceof Error ? e.message : 'Could not play voice feedback.') }
    finally { setSpeaking(false) }
  }
  return <section className="feedback-card"><div className="feedback-title"><div><span className="eyebrow">YAPLY COACH</span><h2>{t.feedback}</h2></div><div className="score"><strong>{feedback.score}</strong><small>/100</small></div></div><p>{feedback.summary}</p><button className="listen-button" onClick={() => void playFeedback()} disabled={speaking}>{speaking ? 'Preparing voice…' : '🔊 Listen to your feedback'}</button>{voiceError && <div className="error-box">{voiceError}</div>}<div className="metrics"><div><strong>{feedback.metrics.word_count}</strong><small>Words</small></div><div><strong>{feedback.metrics.words_per_minute}</strong><small>Words/min</small></div><div><strong>{feedback.metrics.filler_count}</strong><small>Fillers</small></div><div><strong>{feedback.metrics.vocabulary_variety_percent}%</strong><small>Word variety</small></div></div><div className="feedback-columns"><div><h3>💛 {t.strengths}</h3>{feedback.strengths.map((x, i) => <p key={i}>✓ {x}</p>)}</div><div><h3>🌱 {t.improvements}</h3>{feedback.improvements.map((x, i) => <p key={i}>• {x}</p>)}</div></div><div className="transcript"><span className="eyebrow">{t.transcript} · {language === 'hi' ? 'हिंदी' : 'English'}</span><p>{attempt.transcript}</p></div><div className="next-tip"><strong>{t.next}:</strong> {feedback.next_tip}</div><small className="scope">{feedback.assessment_scope}</small></section>
}

export default App
