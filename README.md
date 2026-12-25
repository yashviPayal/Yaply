# Yaply

### Yap your way to  better communication.

**Your daily gym for better communication.**

We have all heard the same advice: "Speak more confidently", "Improve your vocabulary", "Think before you speak", "Practice every day." The problem? Knowing what to do and actually putting it into practice are two very different things.

Yaply is built to bridge that gap.

Yaply is a personal, AI-powered communication coach that turns everyday communication advice into small, structured, actionable practice. Through speaking exercises, reading aloud, discussions, quick-thinking challenges, and real-world scenarios, Yaply helps people develop the ability to express themselves clearly, think on their feet, and communicate with confidence.

Because becoming a better communicator shouldn't stop at knowing what you need to improve. It should start with actually practising it.
---

## Table of Contents

- [The Problem](#the-problem)
- [Our Approach](#our-approach)
- [Core Features](#core-features)
- [How Yaply Works](#how-yaply-works)
- [Feedback Philosophy](#feedback-philosophy)
- [Product Principles](#product-principles)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Privacy and Safety](#privacy-and-safety)
- [Current Version](#current-version)
- [Roadmap](#roadmap)
- [Future Possibilities](#future-possibilities)
- [Contributing](#contributing)
- [License](#license)

---

## The Problem

Being able to communicate effectively is essential in academic, professional, and everyday life. However, communication is rarely developed through deliberate and consistent practice.

Many people struggle with:

- Organizing thoughts quickly when asked an unexpected question.
- Speaking confidently in interviews, presentations, and discussions.
- Using appropriate vocabulary and constructing grammatically correct sentences.
- Identifying awkward phrasing, repeated words, and verbal fillers.
- Expressing opinions and explaining complex ideas clearly.
- Receiving constructive feedback that helps them understand what to improve.

Traditional language-learning platforms primarily emphasize vocabulary, grammar exercises, and language proficiency. While these are important, they do not fully address the broader skill of communication.

**The missing piece is regular practice with meaningful, actionable feedback.**

## Our Approach

Yaply approaches communication as a skill that can be developed through small, consistent exercises.

It combines familiar communication activities with personalized routines, guided practice, and evidence-based feedback.

Users can practise at their own pace, choose the communication skills they want to improve, and gradually expand their learning goals.

The objective is not simply to speak more. It is to communicate better.

## Core Features

The following describes the planned product experience. Features marked as planned are not necessarily implemented in the current release.

### 1. Daily Yap

Short, timed speaking exercises designed to improve spontaneous communication.

Users receive a topic or question and express their thoughts within a limited time.

### 2. Read Aloud

Reading exercises that encourage users to practise reading fluency, sentence delivery, vocabulary, and verbal expression.

### 3. Let's Discuss

Opinion-based prompts and discussion exercises that encourage users to develop arguments, consider different perspectives, and communicate their reasoning.

### 4. Quick Think

Short exercises that challenge users to organize their thoughts and respond to unexpected questions.

### 5. Real-Life Scenarios

Practice situations based on everyday academic and professional interactions, including:

- Interviews
- Presentations
- Networking
- Workplace conversations
- Group discussions
- Introducing yourself and your ideas

### 6. Personalized Daily Practice

Users select their communication goals and interests during onboarding.

Yaply uses these preferences to shape a daily practice routine, recommend relevant activities, and suggest topics that match the user's interests.

### 7. Progress Tracking

Progress should reflect actual improvement in communication skills rather than simply counting completed exercises.

Users can track their development across different skill dimensions and review their overall performance over time.

---

## How Yaply Works

The intended user journey follows a simple cycle:

1. **Choose your goals:** Select the communication skills you want to develop.
2. **Set your preferences:** Select interests and preferred practice duration.
3. **Assess your starting point:** Optionally complete an initial assessment.
4. **Practise daily:** Complete short, personalized communication exercises.
5. **Receive feedback:** Understand strengths, mistakes, and opportunities for improvement.
6. **Try again:** Apply the suggestions and compare subsequent attempts.
7. **Track progress:** Monitor improvement over time.

The experience is designed to make meaningful practice approachable and sustainable.

## Feedback Philosophy

Feedback is one of Yaply's most important product components.

It should be constructive, specific, balanced, and grounded in the user's actual response.

The intended feedback system evaluates:

| Dimension | What it evaluates |
|---|---|
| Grammar | Tense, articles, prepositions, sentence construction, and grammatical correctness |
| Vocabulary | Word choice, repetition, and appropriate vocabulary |
| Clarity | Whether the intended meaning is communicated effectively |
| Structure | Organization and logical flow of ideas |
| Relevance | Whether the response addresses the given prompt |
| Pronunciation | Word-level pronunciation and speech delivery, where supported by audio analysis |
| Fluency | Speech continuity, pacing, and verbal fillers, where supported by audio analysis |

### Corrections, not just scores

Yaply should identify mistakes rather than simply assigning a score.

For relevant exercises, users should be able to see:

- What they originally said.
- What was incorrect or could be improved.
- Why the correction is suggested.
- A more natural or grammatically correct alternative.
- A complete suggested version that preserves their intended meaning.

Pronunciation feedback must be based on audio evidence. It should not be inferred from a transcript alone.

## Product Principles

The product is being developed around the following principles:

**1. Communication over language learning**

Yaply is a communication coach, not a conventional grammar or vocabulary application.

**2. Consistency over intensity**

Short, regular practice should be easier to sustain than occasional lengthy sessions.

**3. Evidence-based feedback**

Feedback should be traceable to the user's actual response rather than generic encouragement.

**4. Personalization**

Exercises should adapt to individual goals, interests, and progress.

**5. AI as an enabler, not a dependency**

Core activities should work wherever possible without requiring an LLM. AI should enhance the experience rather than become a single point of failure.

**6. Provider independence**

AI and speech services should be replaceable without requiring major changes to the application.

**7. Privacy by design**

Raw voice recordings should not be retained by default. Transcript retention and progress storage should follow clearly defined policies.

**8. A focused personal experience**

The initial product focuses on individual practice. Social and community-based practice can be considered in later versions.

---

## Technology Stack

The current project uses the following technologies:

| Layer | Technology |
|---|---|
| Frontend | React |
| Language | TypeScript |
| Build tool | Vite |
| Styling | CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Application format | Progressive Web App (PWA) foundation |

### AI and Speech Technologies

The planned AI architecture is designed around interchangeable providers.

Sarvam AI services are intended to support speech and language capabilities:

- **Saaras:** Speech-to-text transcription.
- **Sarvam 105B:** Language understanding and response evaluation.
- **Bulbul:** Text-to-speech generation.

The application will use provider-independent interfaces and adapters so that alternative services can be introduced without coupling the entire application to one vendor.

These integrations are part of the planned architecture and should not be considered fully implemented in the current release.

---

## Project Structure

The project is organized into frontend and backend applications.

```text
Yaply/
│
├── frontend/
│   ├── public/
│   │   ├── manifest.webmanifest
│   │   ├── sw.js
│   │   └── yaply-icon.svg
│   │
│   ├── src/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.tsx
│   │
│   ├── index.html
│   ├── package.json
│   └── package-lock.json
│
├── backend/
│   └── FastAPI application
│
├── .env.example
├── .gitignore
└── README.md
```

The structure will evolve as onboarding, exercise modules, provider adapters, and backend services are implemented.

---

## Getting Started

### Prerequisites

- Node.js and npm
- Python (for backend development)
- PostgreSQL (when running database-backed functionality)

### Frontend Setup

Clone the repository:

```bash
git clone https://github.com/<your-username>/Yaply.git
cd Yaply
```

Navigate to the frontend:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Build the application:

```bash
npm run build
```

The frontend will be available at the local development URL displayed by Vite.

### Backend Setup

Backend setup instructions will be expanded alongside the backend configuration, environment variables, and database integration.

Do not commit API keys, database credentials, or other secrets.

---

## Privacy and Safety

Yaply is intended to be designed with user privacy and safe interactions in mind.

The product's planned privacy and safety measures include:

- No default long-term retention of raw voice recordings.
- Limited transcript retention under a defined rolling-window policy.
- Longer-term storage of aggregate progress and skill-level feedback.
- Input moderation to detect abusive or inappropriate submissions.
- Output moderation to keep generated content appropriate.
- Protection against malicious instructions embedded in user submissions.
- Secure server-side handling of provider credentials.

The exact transcript retention period and detailed data-management policies will be finalized before production deployment.

---

## Current Version

**Version: 0.1.0 — Initial UI Prototype**

The current release establishes the initial visual direction and frontend foundation for Yaply.

### Available in this version

- Initial responsive application interface.
- Home, practice, feedback, progress, and profile screens.
- Initial PWA foundation.
- Basic browser-based recording interaction.

### Not yet implemented

- Complete onboarding and goal personalization.
- Initial communication-level assessment.
- Production-ready authentication.
- Complete backend integration.
- End-to-end speech transcription and AI evaluation.
- Grammar and pronunciation correction pipeline.
- Provider-independent AI adapters.
- AI fallback and moderation systems.
- Persistent user progress and production-ready data management.

This release is an early foundation, not a complete communication-coaching platform.

---

## Roadmap

### Version 0.2.0 — Personalization and Onboarding

Planned:

- Goal selection with a primary goal.
- Interest-based topic preferences.
- Personalized daily practice routines.
- Preferred daily practice duration.
- Optional initial skill assessment.
- Improved application experience and onboarding flow.

### Version 0.3.0 — Backend and Provider Architecture

Planned:

- Complete frontend-backend integration.
- User and exercise data persistence.
- Generic interfaces for STT, LLM, TTS, and moderation.
- Provider-specific adapters.
- Configurable primary and fallback providers.
- Common structured feedback schema.

### Version 0.4.0 — Intelligent Communication Feedback

Planned:

- Speech transcription integration.
- AI-powered response evaluation.
- Grammar and phrasing corrections.
- Suggested corrected versions of user responses.
- Audio-grounded pronunciation feedback.
- Input and output moderation.
- Graceful fallback when AI services are unavailable.

### Version 0.5.0 — Progress and Personalization

Planned:

- Skill-specific progress tracking.
- Personalized exercise recommendations.
- Baseline assessment and level progression.
- Improved feedback history.
- Rolling transcript retention and aggregate progress storage.

### Version 1.0.0 — Initial Stable Release

Target:

- Complete core communication practice experience.
- Reliable user accounts and persistence.
- Fully integrated AI and speech services.
- Safe and privacy-conscious operation.
- Installable, polished PWA experience.
- Tested and documented core workflows.

---

## Future Possibilities

Features that may be explored beyond the initial release:

- Multilingual communication practice.
- Group discussions and community practice rooms.
- Peer-to-peer communication exercises.
- Advanced pronunciation and speech analysis.
- More specialized practice tracks for professional communication.
- Adaptive learning paths based on long-term performance.

These are exploratory possibilities and are not commitments for the initial release.

---

## Contributing

Yaply is being developed with a focus on building a practical, accessible, and useful communication-coaching experience.

Contributions, suggestions, and feedback are welcome.

When contributing, please:

1. Keep changes focused and maintainable.
2. Avoid coupling application logic directly to external AI providers.
3. Never commit secrets, credentials, or private user recordings.
4. Document new features and important architectural decisions.
5. Include appropriate testing for new functionality.

---

## License

A license will be added before the project is distributed for reuse.

---

**Yaply — A little yap. A lot of growth.**