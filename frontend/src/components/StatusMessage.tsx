import type { Language } from '../services/api'

type Props = { message: string; language: Language }

export default function StatusMessage({ message, language }: Props) {
  const match = message.match(/^\[([A-Z0-9-]+)\]\s*/)
  const code = match?.[1] || 'YAPLY-LOCAL'
  const cleanMessage = match ? message.slice(match[0].length) : message
  const playful = language === 'hi'
    ? 'ओह! एक छोटी तकनीकी गड़बड़ी। कोड से हमें कारण ढूँढने में मदद मिलेगी।'
    : 'Oops, a tiny technical wobble. The code helps us track down the gremlin.'
  return (
    <div className="error-box" role="alert" aria-live="polite">
      <strong>{code}</strong>
      <span>{cleanMessage}</span>
      <small>{playful}</small>
    </div>
  )
}
