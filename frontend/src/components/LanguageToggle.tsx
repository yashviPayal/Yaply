import type { Language } from '../services/api'

type Props = {
  value: Language
  onChange: (language: Language) => void
  compact?: boolean
  wide?: boolean
}

export default function LanguageToggle({ value, onChange, compact = false, wide = false }: Props) {
  return (
    <div className={`language-toggle${wide ? ' wide' : ''}`} role="group" aria-label="Choose language">
      <button type="button" className={value === 'en' ? 'selected' : ''} aria-pressed={value === 'en'} onClick={() => onChange('en')}>
        {compact ? 'EN' : 'English'}
      </button>
      <button type="button" className={value === 'hi' ? 'selected' : ''} aria-pressed={value === 'hi'} onClick={() => onChange('hi')}>
        {compact ? 'हि' : 'हिन्दी'}
      </button>
    </div>
  )
}
