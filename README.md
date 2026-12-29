# Yaply
### Yap your way to growth.

**A personal AI communication coach that helps you become a more confident, clear and effective communicator — one conversation at a time.**

Yaply is built around a simple idea: *being told to speak more isn't enough. You need useful feedback on how you communicate.*

Instead of generic speaking tips, Yaply turns everyday practice into a feedback loop: **Practice → Get feedback → Improve → Try again.**

## What Yaply can do

- **Daily Yap:** Practise speaking on a prompt, get your response transcribed and receive AI-powered feedback.
- **Read Aloud:** Read a passage and get feedback by comparing your spoken response with the original text.
- **Let's Discuss:** Explore a topic through discussion, with AI-assisted relevance checks, adaptive follow-up questions and gentle redirection.
- **Pronunciation Studio:** Reusable pronunciation practice based on speech recognition and word matching.
- **Personalised topics:** Generate topics using interests and communication goals.
- **Actionable feedback:** Get grammar corrections, clearer sentence suggestions, vocabulary improvements and alternative ways to express your thoughts.
- **Progress tracking:** Save practice attempts and track progress through your account.
- **Hindi and English:** Hindi interface support with an independent practice-language selection.
- **Voice feedback:** Hear feedback using text-to-speech.
- **Guest and account access:** Try the experience as a guest or sign in to retain account progress.

## How it works

1. Choose an activity and practise speaking.
2. Yaply processes your audio and generates a transcript.
3. AI analyses your response and provides specific feedback.
4. Review corrections and suggested alternatives.
5. Practise again and build on your progress.

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript, Vite |
| UI | Responsive, mobile-first web interface |
| Backend | Python, FastAPI |
| Database | Supabase / PostgreSQL |
| Authentication | Supabase Auth, Row Level Security |
| Speech-to-text | Sarvam Saaras v4 |
| AI feedback & topic generation | Sarvam 105B |
| Text-to-speech | Sarvam Bulbul v4 Flash |
| Deployment approach | Installable Progressive Web App (PWA) |

### AI pipeline

- **Saaras v4:** Converts speech into text.
- **Sarvam 105B:** Analyses responses, generates feedback and personalised topics, and evaluates discussion relevance.
- **Bulbul v4 Flash:** Converts feedback into audio.

AI capabilities are organised into reusable services rather than tightly coupling the product to one activity or model provider.

## Build journey

| Version | What changed |
|---|---|
| **Build 01 — UI Prototype** | Established the mobile-first product experience: home, six practice categories, recording interface, progress and profile screens, and PWA foundation. |
| **Build 02 — Functional Foundation** | Introduced FastAPI, PostgreSQL persistence, real audio recording, Saaras transcription, transcript-based feedback, attempts and streak tracking. |
| **Build 03 — Supabase Edition** | Moved persistence to Supabase; integrated Sarvam 105B feedback and Bulbul voice output; delivered the Daily Yap flow in English and Hindi. |
| **Build 04 — Core Practice Experience** | Added email/password authentication, account-based progress, Read Aloud, Let's Discuss, reusable Pronunciation Studio and richer feedback. |
| **Build 05 — UX & Personalisation Foundation** | Improved mobile usability, expanded Hindi UI, separated interface and practice languages, introduced reusable UI modules, faster batched topic generation, caching and diagnostic error codes. |
| **Build 06 — Intelligent Discussion** | Personalised topics using interests and goals; added semantic relevance assessment, adaptive follow-up questions and gentle redirection in Let's Discuss. |

## Product and engineering decisions

| Decision | Why it matters |
|---|---|
| Feedback over generic advice | Speaking more is not enough; users need to know what to improve and how. |
| Focused end-to-end flows | Build usable experiences before expanding the activity catalogue. |
| Modular AI services | Keep speech, feedback, topic generation and discussion logic independently maintainable and replaceable. |
| Provider abstraction and fallbacks | Reduce dependence on a single AI provider and handle service failures gracefully. |
| Separate UI and practice languages | Users should be able to navigate in Hindi while practising in English, or choose another supported combination. |
| Mobile-first PWA | Make daily practice accessible without requiring a native app installation. |
| Honest feedback boundaries | Speech recognition is not the same as phoneme-level pronunciation assessment; avoid claiming capabilities the system does not measure. |
| Privacy-conscious audio handling | Process audio for the exercise rather than building a product around retaining voice recordings. |

## Current scope and next steps

Yaply currently focuses on its core practice experience: Daily Yap, Read Aloud, Let's Discuss and Pronunciation Studio.

The next direction is to deepen the quality of feedback and expand practice into more real-world situations.

Potential extensions include:
- Quick Thinking and spontaneous-response exercises.
- Real-life roleplay and interview simulations.
- More robust acoustic pronunciation assessment.
- Deeper progress insights and personalised learning routines.
- Expanded language support and conversation experiences.

These are future directions, not claims about currently shipped functionality.

## Why Yaply?

Most communication advice tells you to speak more, practise daily or try impromptu topics. But without meaningful feedback, it is difficult to know whether you are actually improving.

**Yaply closes that gap.**

It is an attempt to make communication improvement practical, personalised and measurable — not another app that simply asks you to keep talking.

---

**Built with curiosity, product thinking and AI.**

*Yap your way to growth.*
