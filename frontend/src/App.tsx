import { useEffect, useRef, useState } from 'react'
import './App.css'

type Tab = 'home' | 'practice' | 'progress' | 'profile'
type Exercise = {
  id: string
  title: string
  subtitle: string
  category: string
  duration: string
  level: string
  icon: string
  color: string
  prompt: string
}

const exercises: Exercise[] = [
  { id: 'daily-yap', title: 'The Daily Yap', subtitle: 'Speak without overthinking', category: 'Speaking', duration: '1 min', level: 'Easy', icon: '🎙️', color: 'peach', prompt: 'If you could instantly become great at one skill, what would it be and why?' },
  { id: 'read-aloud', title: 'Read it out', subtitle: 'Bring words to life', category: 'Reading', duration: '2 min', level: 'Easy', icon: '📖', color: 'lilac', prompt: 'Read a short passage aloud. Focus on clear words, natural pauses and a comfortable pace.' },
  { id: 'lets-discuss', title: "Let's discuss", subtitle: 'Explore an idea together', category: 'Discussion', duration: '3 min', level: 'Medium', icon: '💬', color: 'mint', prompt: 'Do you think social media brings people closer together or makes us feel more isolated? Pick a side and explain your thinking.' },
  { id: 'quick-think', title: 'Quick Think', subtitle: 'Your brain, on the spot', category: 'Impromptu', duration: '1 min', level: 'Medium', icon: '⚡', color: 'yellow', prompt: 'You have one minute to convince someone to try a hobby you love. Go!' },
  { id: 'real-life', title: 'Real-life rehearsal', subtitle: 'Practise for the moments that matter', category: 'Scenarios', duration: '4 min', level: 'Medium', icon: '🧑‍💼', color: 'blue', prompt: 'You are meeting a new teammate for the first time. Introduce yourself and make the conversation feel natural.' },
  { id: 'story-time', title: 'Story time', subtitle: 'Make everyday moments interesting', category: 'Storytelling', duration: '2 min', level: 'Easy', icon: '✨', color: 'pink', prompt: 'Tell a short story about a time something did not go as planned, but turned out okay.' },
]

const categories = [
  { name: 'Speaking', icon: '🎙️', color: 'peach', detail: 'Find your flow' },
  { name: 'Reading', icon: '📖', color: 'lilac', detail: 'Read with expression' },
  { name: 'Discussion', icon: '💬', color: 'mint', detail: 'Build your point of view' },
  { name: 'Impromptu', icon: '⚡', color: 'yellow', detail: 'Think on your feet' },
  { name: 'Scenarios', icon: '🎭', color: 'blue', detail: 'Practise real moments' },
  { name: 'Storytelling', icon: '✨', color: 'pink', detail: 'Tell it your way' },
]

function Icon({ name }: { name: string }) {
  const common = { width: 20, height: 20, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.8, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const }
  if (name === 'home') return <svg {...common}><path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z" /></svg>
  if (name === 'practice') return <svg {...common}><circle cx="12" cy="12" r="9"/><path d="m10 8 6 4-6 4z"/></svg>
  if (name === 'progress') return <svg {...common}><path d="M4 19V5m0 14h17"/><path d="m7 15 4-4 3 2 6-7"/></svg>
  if (name === 'profile') return <svg {...common}><circle cx="12" cy="8" r="3.5"/><path d="M5 21c.5-4 3-6 7-6s6.5 2 7 6"/></svg>
  if (name === 'arrow') return <svg {...common}><path d="M5 12h14m-6-6 6 6-6 6"/></svg>
  if (name === 'back') return <svg {...common}><path d="m15 18-6-6 6-6"/></svg>
  if (name === 'clock') return <svg {...common}><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>
  if (name === 'flame') return <svg {...common}><path d="M12 22c4 0 7-3 7-7 0-3-2-5-4-8 0 3-2 4-2 4 0-4-2-7-5-9 1 5-3 7-3 13 0 4 3 7 7 7Z"/><path d="M12 22c-2 0-3-2-3-4s2-3 3-5c1 2 3 3 3 5s-1 4-3 4Z"/></svg>
  return <svg {...common}><circle cx="12" cy="12" r="9"/></svg>
}

function App() {
  const [tab, setTab] = useState<Tab>('home')
  const [selected, setSelected] = useState<Exercise | null>(null)
  const [recording, setRecording] = useState(false)
  const [seconds, setSeconds] = useState(0)
  const [recorded, setRecorded] = useState(false)
  const [filter, setFilter] = useState('All')
  const [showInstallHint, setShowInstallHint] = useState(false)
  const recorderRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])
  const streamRef = useRef<MediaStream | null>(null)

  useEffect(() => {
    if (!recording) return
    const timer = window.setInterval(() => setSeconds((value) => {
      if (value >= 59) {
        stopRecording()
        return 60
      }
      return value + 1
    }), 1000)
    return () => window.clearInterval(timer)
  }, [recording])

  useEffect(() => {
    const isStandalone = window.matchMedia('(display-mode: standalone)').matches
    if (!isStandalone && !localStorage.getItem('yaply-install-dismissed')) setShowInstallHint(true)
  }, [])

  function openExercise(exercise: Exercise) {
    setSelected(exercise)
    setSeconds(0)
    setRecorded(false)
    setRecording(false)
  }

  async function startRecording() {
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === 'undefined') {
      alert('Audio recording is not supported in this browser. Try the latest Chrome or Safari over HTTPS or localhost.')
      return
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      streamRef.current = stream
      chunksRef.current = []
      const recorder = new MediaRecorder(stream)
      recorderRef.current = recorder
      recorder.ondataavailable = (event) => { if (event.data.size > 0) chunksRef.current.push(event.data) }
      recorder.onstop = () => {
        setRecorded(chunksRef.current.length > 0)
        stream.getTracks().forEach((track) => track.stop())
        streamRef.current = null
      }
      recorder.start()
      setSeconds(0)
      setRecorded(false)
      setRecording(true)
    } catch {
      alert('Microphone permission was not granted. You can still explore the practice screens.')
    }
  }

  function stopRecording() {
    const recorder = recorderRef.current
    if (recorder && recorder.state !== 'inactive') recorder.stop()
    setRecording(false)
  }

  function resetPractice() {
    if (recorderRef.current?.state === 'recording') recorderRef.current.stop()
    streamRef.current?.getTracks().forEach((track) => track.stop())
    setRecording(false)
    setRecorded(false)
    setSeconds(0)
  }

  function closeExercise() {
    resetPractice()
    setSelected(null)
  }

  const filteredExercises = filter === 'All' ? exercises : exercises.filter((exercise) => exercise.category === filter)

  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="brand" onClick={() => { setTab('home'); setSelected(null) }} aria-label="Yaply home">
          <span className="brand-mark">y.</span><span>yaply<span className="brand-dot">.</span></span>
        </button>
        <div className="topbar-right">
          <div className="streak-pill"><span>🔥</span><strong>3</strong><span className="streak-label">day streak</span></div>
          <button className="avatar" onClick={() => setTab('profile')} aria-label="Open profile">Y</button>
        </div>
      </header>

      <main className="main-content">
        {selected ? (
          <section className="exercise-view">
            <button className="back-button" onClick={closeExercise}><Icon name="back"/> Back to practice</button>
            <div className={`exercise-hero ${selected.color}`}>
              <span className="exercise-emoji">{selected.icon}</span>
              <span className="eyebrow">{selected.category} · {selected.duration}</span>
              <h1>{selected.title}</h1>
              <p>{selected.subtitle}</p>
            </div>
            <div className="prompt-card">
              <span className="eyebrow">YOUR PROMPT</span>
              <h2>{selected.prompt}</h2>
              <p>Take a breath, gather your thoughts, and express yourself in your own words.</p>
            </div>
            <div className="record-card">
              <div className="record-topline"><span className="eyebrow">YOUR PRACTICE</span><span className="time-label"><Icon name="clock"/> {String(Math.floor(seconds / 60)).padStart(2, '0')}:{String(seconds % 60).padStart(2, '0')} / 01:00</span></div>
              <div className={`record-orb ${recording ? 'is-recording' : ''}`}><span>{recording ? '🎙️' : recorded ? '✓' : '🎤'}</span></div>
              <h3>{recording ? 'You’re on a roll!' : recorded ? 'Nice work showing up.' : 'Ready when you are.'}</h3>
              <p>{recording ? 'Speak naturally. You can stop whenever you’re ready.' : recorded ? 'Your recording is captured on this device for this demo.' : 'Find a quiet spot and tap below to start your one-minute practice.'}</p>
              <div className="record-actions">
                {!recording && !recorded && <button className="button-primary" onClick={startRecording}>Start speaking <Icon name="arrow"/></button>}
                {recording && <button className="button-primary button-stop" onClick={stopRecording}>Finish recording</button>}
                {recorded && <><button className="button-primary" onClick={() => alert('AI feedback will be connected in the next build. Your recording is not uploaded yet.')}>Get my feedback <Icon name="arrow"/></button><button className="button-quiet" onClick={resetPractice}>Try again</button></>}
              </div>
              <span className="privacy-note">🔒 Your microphone is only active after you press Start.</span>
            </div>
            <div className="coach-note"><span>💡</span><p><strong>A tiny tip:</strong> Don’t aim for perfect. Aim to finish your thought. You can polish it on the next try.</p></div>
          </section>
        ) : (
          <>
            {tab === 'home' && <Home onStart={() => setTab('practice')} onExercise={openExercise} />}
            {tab === 'practice' && <Practice onExercise={openExercise} filter={filter} setFilter={setFilter} exercises={filteredExercises} />}
            {tab === 'progress' && <Progress />}
            {tab === 'profile' && <Profile />}
          </>
        )}
      </main>

      {!selected && <nav className="bottom-nav" aria-label="Main navigation">
        {([['home', 'Home'], ['practice', 'Practice'], ['progress', 'Progress'], ['profile', 'You']] as [Tab, string][]).map(([id, label]) => (
          <button key={id} className={`nav-item ${tab === id ? 'active' : ''}`} onClick={() => setTab(id)}>
            <Icon name={id}/><span>{label}</span>
          </button>
        ))}
      </nav>}

      {showInstallHint && !selected && <div className="install-hint"><span>📲</span><p><strong>Yaply goes wherever you do.</strong><br/>Add it to your home screen for a more app-like feel.</p><button onClick={() => { setShowInstallHint(false); localStorage.setItem('yaply-install-dismissed', '1') }} aria-label="Dismiss install tip">×</button></div>}
    </div>
  )
}

function Home({ onStart, onExercise }: { onStart: () => void; onExercise: (exercise: Exercise) => void }) {
  return <div className="page-stack">
    <section className="welcome-row"><div><span className="eyebrow">THURSDAY, YOUR DAILY RESET</span><h1>Hey, you<span className="wave">✌️</span><br/>ready to yap?</h1><p>A little practice goes a long way.</p></div><div className="sun-doodle">☀️</div></section>
    <section className="daily-card"><div className="daily-card-top"><span className="daily-tag">✦ TODAY’S DAILY YAP</span><span className="duration-tag">1 MIN</span></div><div className="daily-illustration">🗣️<span>💭</span></div><h2>Small talk, big energy.</h2><p>If you could have dinner with anyone, living or from history, who would it be and what would you ask them?</p><button className="button-dark" onClick={() => onExercise(exercises[0])}>Take today’s challenge <Icon name="arrow"/></button><div className="daily-foot"><span>⭐ Earn 20 yap points</span><span>🌱 Beginner friendly</span></div></section>
    <section className="section-block"><div className="section-heading"><div><span className="eyebrow">PICK YOUR PRACTICE</span><h2>What are we working on?</h2></div><button className="text-link" onClick={onStart}>See all <Icon name="arrow"/></button></div><div className="category-grid">{categories.map((item) => <button className="category-card" key={item.name} onClick={() => onExercise(exercises.find((exercise) => exercise.category === item.name) ?? exercises[0])}><span className={`category-icon ${item.color}`}>{item.icon}</span><strong>{item.name}</strong><small>{item.detail}</small></button>)}</div></section>
    <section className="section-block continue-card"><div className="continue-art">🌈</div><div><span className="eyebrow">A QUICK REMINDER</span><h2>You don’t need to sound impressive. You just need to start.</h2><p>Show up for one minute today. That counts.</p></div></section>
  </div>
}

function Practice({ onExercise, filter, setFilter, exercises: visibleExercises }: { onExercise: (exercise: Exercise) => void; filter: string; setFilter: (value: string) => void; exercises: Exercise[] }) {
  const filters = ['All', ...categories.map((category) => category.name)]
  return <div className="page-stack"><section className="page-intro"><span className="eyebrow">YOUR PRACTICE PLAYGROUND</span><h1>Pick a way<br/>to <span className="text-highlight">express yourself.</span></h1><p>No grades. No pressure. Just progress, one yap at a time.</p></section><div className="filter-row">{filters.map((item) => <button key={item} className={`filter-chip ${filter === item ? 'selected' : ''}`} onClick={() => setFilter(item)}>{item}</button>)}</div><div className="exercise-list">{visibleExercises.map((exercise) => <button className="exercise-list-card" key={exercise.id} onClick={() => onExercise(exercise)}><span className={`list-emoji ${exercise.color}`}>{exercise.icon}</span><span className="exercise-copy"><strong>{exercise.title}</strong><small>{exercise.subtitle}</small><em>{exercise.duration} · {exercise.level}</em></span><span className="list-arrow"><Icon name="arrow"/></span></button>)}</div></div>
}

function Progress() {
  return <div className="page-stack"><section className="page-intro"><span className="eyebrow">LOOK AT YOU GO</span><h1>Your growth,<br/><span className="text-highlight">in the making.</span></h1><p>Every little practice adds up. Keep showing up for yourself.</p></section><div className="stats-grid"><div className="stat-card peach"><span>🔥</span><strong>3 days</strong><small>Current streak</small></div><div className="stat-card lilac"><span>🎙️</span><strong>12 min</strong><small>Time spent yapping</small></div><div className="stat-card mint"><span>⭐</span><strong>140</strong><small>Yap points</small></div><div className="stat-card yellow"><span>🌱</span><strong>4</strong><small>Sessions completed</small></div></div><section className="progress-panel"><div className="section-heading"><div><span className="eyebrow">YOUR WEEK</span><h2>Little steps, big things.</h2></div><span className="week-label">This week</span></div><div className="week-bars">{[['M',30],['T',65],['W',42],['T',82],['F',0],['S',0],['S',0]].map(([day, height], index) => <div className="week-day" key={index}><div className="bar-track"><div className={`bar-fill ${index === 3 ? 'today' : ''}`} style={{ height: `${height}%` }}/></div><small>{day}</small></div>)}</div><p className="progress-footnote">Your next tiny win is just one practice away. 💛</p></section><div className="coming-soon"><span>✨</span><div><strong>Skill insights are on their way</strong><p>Soon you’ll see how your clarity, structure and expression grow over time.</p></div></div></div>
}

function Profile() {
  return <div className="page-stack"><section className="page-intro"><span className="eyebrow">YOUR LITTLE CORNER</span><h1>All about<br/><span className="text-highlight">you.</span></h1><p>This is your space. Make it yours.</p></section><div className="profile-card"><div className="profile-avatar">Y</div><h2>Yapling in progress</h2><p>Your communication journey starts here.</p><span className="profile-level">🌱 Curious beginner</span></div><div className="settings-list"><div><span>🌍</span><strong>Practice language</strong><small>English · More languages soon</small></div><div><span>🎯</span><strong>Your goal</strong><small>Become a better communicator</small></div><div><span>🔔</span><strong>Daily nudge</strong><small>Gentle reminders · Coming soon</small></div></div><p className="profile-disclaimer">Your profile and progress are currently demo data stored in this experience. Account sync is coming in a future build.</p></div>
}

export default App
