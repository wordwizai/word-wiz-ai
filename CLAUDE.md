# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Word Wiz AI is an educational web app helping children learn to read through **phoneme-level pronunciation feedback**. It uses a FastAPI backend for audio processing with wav2vec2-TIMIT-IPA models (IPA phoneme output) and a React frontend with optional client-side ML inference via Transformers.js.

Main Website: [wordwizai.com](https://wordwizai.com)

## Architecture

```
Frontend (Vercel) ←→ FastAPI Backend (AWS EC2) ←→ External APIs (OpenAI, Google TTS)
     │                     │
     │              ┌──────┴──────────┐
     │              │  ONNX Runtime   │  ← 2-3x faster than PyTorch
     │              │  PhonemeExtractor│
     └──────────────│  wav2vec2-TIMIT │
  (optional client  │  IPA model      │
   Transformers.js) └─────────────────┘
```

**Tech Stack:**
- Frontend: React.js, Tailwind CSS v4, shadcn/ui + Radix primitives
- Backend: FastAPI (Python), ONNX Runtime for ML inference
- AI/NLP: OpenAI API (GPT), Wav2Vec2 for phoneme transcription
- Database: MySQL (prod) / SQLite (dev) with Alembic migrations
- TTS: Google Cloud TTS (default), ElevenLabs (alternative)

## Development Commands

### Backend (from `/backend`)
```bash
pip install -r requirements.txt
python dev_server.py                                    # Dev server on :8000, local SQLite (dev/dev.db), seeded
python dev_server.py --reset                            # Wipe dev/dev.db and reseed
python main.py                                          # Uses DATABASE_URL from .env (the shared RDS DB!)
python -m tests.analysis.run_analysis_tests             # Analysis tests
python -m tests.extraction.run_extraction_tests         # Extraction tests
python -m tests.system.run_system_tests                 # Full E2E tests
python -m tests.benchmark.run --name <config>           # Accuracy benchmark on speechocean762 (see tests/benchmark/README.md)
python -m tests.benchmark.compare <base.json> <cand.json>  # Accept or reject a change against a baseline run
```

### Frontend (from `/frontend`)
```bash
npm install && npm run dev      # Dev server on :5173
npm run build                   # Production build
npm run build:prerender         # Build with prerendering
npm run lint                    # Run ESLint
npm run preview                 # Preview production build
```

### Database Migrations
```bash
cd backend
alembic revision --autogenerate -m "description"  # Generate migration
alembic upgrade head                              # Apply migrations
alembic downgrade -1                              # Rollback one migration
```

## Deployment (Frontend → Vercel)

Pushing to `main` deploys the frontend to production (wordwizai.com). Merging a
branch into `main` and pushing it is the whole deploy. There is no need to also
trigger one from the Vercel CLI, dashboard or MCP, which would just build the
same commit twice. No other branch deploys, so there are no preview URLs.

The Vercel project is `word-wiz-ai`, linked to the `wordwizai/word-wiz-ai` repo,
with `frontend/` as its Root Directory. That makes `frontend/vercel.json` the
live config. The root `vercel.json` is never read and only mirrors the `git`
block so the two files agree. Branch filtering is this block:

```json
"git": { "deploymentEnabled": { "main": true, "**": false } }
```

- **Use `**`, not `*`.** Vercel matches branch names with minimatch, where `*`
  does not cross `/`. With `*`, branches like `feat/...` and `seo/...` would
  fall through to the default (deploy) and each get a preview build. When a
  branch matches more than one rule, any `true` wins, which is why `main` still
  deploys.
- **A plain `"deploymentEnabled": false` turns off `main` too.** That was the
  setting from Aug 2025 until Oct 2026, and production quietly stayed on
  whatever had last been deployed by hand.
- To get preview deploys for every branch, delete the `"**": false` line.

The build runs `npm run build` (Vite, then `scripts/prerender.mjs`, which
renders every route with `@sparticuz/chromium`) and takes about 3–4 minutes. A
failed build never gets the production domains, so wordwizai.com keeps serving
the last good deployment.

### Verify after deploying

```bash
cd frontend && npm run verify:live
```

This checks that each page family is served as prerendered HTML rather than the
SPA shell, and that `llms.txt`, `sitemap.xml` and `robots.txt` are real files.
Build status and logs are on the project's Deployments tab in Vercel.

### Rollback

Use Instant Rollback on the Deployments tab, or `vercel rollback <deployment-url>`.
**After a rollback, Vercel turns off auto-assignment of production domains.**
Later pushes to `main` still build but do not go live. Once the fix is merged,
promote its deployment by hand (Promote in the dashboard, or
`vercel promote <deployment-url>`), which also turns auto-assignment back on.

### Frontend and backend ship separately

A merge to `main` puts the frontend live within minutes but does not touch the
backend, which still needs the manual EC2 deploy below. If a change touches
both, it might be worth deploying the backend first so the new frontend never
calls a route that doesn't exist yet.

## Deployment (Backend → AWS EC2)

The backend runs on an EC2 box behind nginx, as three Docker Compose services
(`backend`, `nginx`, `certbot`). The frontend deploys itself from `main` (see
above), so only the backend needs manual steps.

**Connection details are deliberately not in this file — this repo is public.**
Set them locally (e.g. in your shell profile or an untracked `.env.deploy`):

```bash
export WWAI_HOST=<ec2-public-ip>       # the box behind api.wordwizai.com
export WWAI_USER=ubuntu
export WWAI_KEY=/path/to/your-ec2-key.pem   # chmod 600; never commit
```

### Deploy

`scripts/deploy-backend.sh` (or `/deploy-backend` in Claude Code) runs these
steps and the checks below from your laptop. `--check` is a read-only connection test.
By hand:

```bash
ssh -i "$WWAI_KEY" "$WWAI_USER@$WWAI_HOST"
cd ~/word-wiz-ai && git pull
cd backend && docker compose up -d --build backend
```

`compose up --build` builds the new image while the old container keeps
serving, then swaps. A failed build leaves the running container untouched,
so a broken build degrades to "nothing changed" rather than an outage.

### Verify after deploying

Health routes live under `/health/` (the router carries its own prefix, so
`main.py` includes it without one). `/` legitimately 404s — there is no root
route; use `/docs` as the liveness signal.

```bash
curl -sk https://localhost:8443/docs -o /dev/null -w "%{http_code}\n"   # expect 200
curl -sk https://localhost:8443/health/system-resources                 # cpu/mem/disk
curl -sk https://localhost:8443/openapi.json | python3 -c \
  "import sys,json;print(len(json.load(sys.stdin)['paths']),'routes')"  # expect >= 31
docker compose logs backend --tail 50      # confirm the phoneme model loaded
```

In the startup log, confirm `[OK] ONNX Runtime backend loaded successfully`.
If you instead see `[WARN] ONNX loading failed ... falling back to PyTorch`,
**stop and fix it** — see the fast-model trap in Troubleshooting below.

### Rollback

```bash
cd ~/word-wiz-ai && git checkout <previous-sha>
cd backend && docker compose up -d --build backend
```

### Constraints to respect

- **Memory is the binding limit.** The box has ~3.8 GB and idles near 83%
  used, with the container holding ~2.3 GB. There is ~4 GB of swap, so builds
  succeed but thrash. Do not enable anything that loads a second model
  (notably `WWAI_ASR_FALLBACK`, which pulls a ~1.2 GB wav2vec2 on top of the
  resident ONNX model) without first raising memory or preloading at startup.
- **`restart: no`** — the container does not come back on its own. If it dies,
  it stays dead until someone runs `compose up -d`.
- **The server's `docker-compose.yml` has drifted from git.** The committed
  file sets `deploy.resources.limits` (1.5 g / 1.3 cpu); the server has those
  deleted, so production is effectively uncapped. Reconcile before trusting
  the committed file as a description of production.
- TLS certs come from a `letsencrypt` Docker volume mounted read-only into
  both `backend` and `nginx`; the `certbot` service renews them. Uvicorn
  terminates TLS itself on 8443, and nginx also proxies 443 → `backend:8443`.

## Audio Analysis Pipeline (9 Steps)

1. User reads sentence → Audio recorded in browser (MediaRecorder API)
2. Audio sent via WebSocket (primary) or SSE (fallback) to `/ai/ws/audio-analysis`
3. Backend validates & preprocesses audio (16kHz, mono, noise reduction)
4. **Phoneme extraction**: ONNX Runtime extracts IPA phonemes (or use client phonemes if provided)
5. **Word extraction**: Detect word boundaries via energy analysis
6. **Alignment**: Dynamic programming aligns phonemes to expected words
7. **PER calculation**: Compute Phoneme Error Rate per word & overall
8. **GPT feedback**: Mode-specific prompt → JSON response → TTS audio generation
9. Results streamed back: `processing_started` → `analysis` → `gpt_response` → `audio_feedback_file` → `complete`

## Backend Architecture

### Core Structure
- **`routers/`**: API endpoints
  - `ai.py` - WebSocket/audio analysis handler
  - `auth.py` - JWT authentication
  - `activities.py` - Activity management
  - `session.py` - Session management
  - `google_auth.py` - Google OAuth integration
  - `phonics.py` - The phonics path, a child's assignments, starting pattern sessions
  - `assignments.py` - Teachers assigning phonics patterns to a class (mounted under `/classes`)

- **`core/`**: Main processing logic
  - `phoneme_assistant.py` - Orchestrates the entire pipeline
  - `phoneme_extractor_onnx.py` - ONNX-based phoneme extraction (2-3x faster)
  - `phoneme_extractor.py` - PyTorch fallback
  - `process_audio.py` - Audio preprocessing
  - `word_extractor.py` - Word boundary detection
  - `text_to_audio.py` - TTS generation (Google Cloud TTS, ElevenLabs)
  - `grapheme_to_phoneme.py` - Ground truth phoneme generation
  - `gpt_output_validator.py` - Validates GPT JSON responses

- **`core/modes/`**: Practice mode implementations (inherit from `BaseMode`)
  - `unlimited.py` - Unlimited practice mode
  - `story.py` - Story-based practice
  - `choice_story.py` - Interactive choice stories
  - `phonics_pattern.py` - One phonics pattern, word lines then sentences, no GPT

- **`core/gpt_prompts/`**: Versioned `.txt` files for GPT prompts
  - Auto-appends `ssml_instruction.txt` for TTS formatting

- **`models/`**: SQLAlchemy database models
- **`schemas/`**: Pydantic request/response schemas

### Model Selection
```python
# Environment: USE_ONNX_BACKEND=true (default, 2-3x faster)
# Falls back to PyTorch if ONNX fails
self.phoneme_extractor = PhonemeExtractorONNX()
```

## Frontend Architecture

### Structure
- **`src/pages/`**: Page components (Dashboard, Practice, Settings, etc.)
- **`src/components/`**: Reusable UI components
  - `practice/` - Practice mode components
  - `ui/` - shadcn/ui components
- **`src/contexts/`**: React Context providers (AuthContext, SettingsContext, ThemeContext)
- **`src/hooks/`**: Custom React hooks
  - `useAudioTransport.ts` - Abstracts WebSocket/SSE audio transport
- **`src/services/`**: Service layers
  - `phonemeExtractor.ts` - Client-side ML inference via Transformers.js
- **`src/api.ts`**: Centralized API calls using axios

### Styling Conventions
- **UI Framework**: shadcn/ui + Radix primitives
- **CSS**: Tailwind CSS v4 with oklch color space
- **Color System**: CSS variables in `src/index.css`. What each one means and where it goes is in `DESIGN.md` at the repo root.
- **Theme Support**: Light/dark mode via ThemeContext
- **Patterns**: `DESIGN.md` is the visual authority ("Sound Boxes"). In short, one action color (Wizard Hat Violet), a pastel for every activity (`activityPastel`), flat white surfaces with shadows only on things that float, on pastel activity cards and on marketing demo cards (which sit on a soft violet glow), rounded corners (16px cards and tiles, 24px big containers), and no gradient headline text or gradient buttons. `PRODUCT.md` has who the product serves. `.impeccable/design.json` is generated from `DESIGN.md`, so edit `DESIGN.md` rather than the JSON.

### WebSocket Message Types

**Client → Server:**
```json
{
  "type": "analyze_audio",
  "audio_base64": "...",
  "attempted_sentence": "...",
  "session_id": 123,
  "client_phonemes": [["ð", "ə"], ["k", "æ", "t"]],
  "client_words": [...]
}
```

**Server → Client (streamed):**
```json
{"type": "processing_started"}
{"type": "analysis", "data": {...}}
{"type": "gpt_response", "data": {...}}
{"type": "next_sentence", "data": {"sentence": "...", "line_index": 2, "line_count": 7}} // next line to read; line_* for pattern sessions
{"type": "session_complete", "data": {...}} // pattern sessions only: the score after the last line
{"type": "audio_feedback_file", "audio_base64": "..."}
{"type": "complete"}
{"type": "error", "message": "..."} // on failure
```

## Key Concepts

### Phonemes vs. Graphemes
- **Phoneme**: Actual sound unit, e.g., /æ/ in "cat" (IPA notation)
- **Grapheme**: Written letter(s), e.g., "a" in "cat"
- System analyzes **phonemes** for pronunciation accuracy, not spelling

### PER (Phoneme Error Rate)
- Levenshtein distance at phoneme level: `(substitutions + deletions + insertions) / total_phonemes`
- Lower PER = better pronunciation (0.0 = perfect, 1.0 = completely wrong)
- Computed per-word AND overall for granular feedback

### Hybrid Processing
- **Client extracts phonemes** (Transformers.js) if device capable (4GB+ RAM, WebAssembly)
- **Server validates & completes analysis** (word extraction, alignment, GPT prompting)
- Reduces latency (no audio upload time) & server load while maintaining quality

### Sessions vs. Activities
- **Activity**: Template with `activity_type` + `activity_settings` JSON
- **Session**: User instance of an activity, tracks progress via `FeedbackEntry` records
- `activity_settings` stores mode-specific config (e.g., `first_sentence`, `story_name`)

### Phonics curriculum
- The 113 practice-word patterns (`frontend/src/data/phonicsPatterns.ts`) are ordered into 18 units in `frontend/src/data/phonicsCurriculum.json`.
- The backend can't see the frontend, so `python scripts/export_phonics_data.py` (from `/backend`) copies both into `backend/data/phonics_patterns.json`. Run it after editing either file and redeploy the backend. `tests/test_guest_router.py` fails while the copy is stale.
- A pattern session reads the word list in lines of up to five words, then the sentences. Its score (pattern words read right) lives in `pattern_sessions`, beside `sessions`. All pattern sessions share one hidden `phonics-pattern` activity.
- Teachers assign patterns with `assignments` and `assignment_students`. Status (not started, in progress, mastered at 80%, needs practice) is always computed from sessions in `crud/phonics_progress.py`, never stored.
- Children see the path at `/practice/phonics`. It sits under `/practice` so the prerender step skips it, which leaves `/phonics` free for a public page.
- Backend tests for all of this run from `/backend` with `PYTHONUTF8=1 python -m unittest tests.test_phonics_data tests.test_phonics_models tests.test_phonics_scoring tests.test_phonics_sessions tests.test_phonics_mode tests.test_phonics_progress tests.test_assignments_api tests.test_phonics_api tests.test_guest_router`. They use in-memory SQLite.

### Measuring reading improvement
- `python -m scripts.reading_improvement` (from `/backend`) compares each account's first and second try at a phonics pattern and prints totals only. `docs/READING_IMPROVEMENT.md` says which claims the result can support. Read it before quoting a number. `--live` reads children's scores and needs Bruce's approval each time.
- Tests: `PYTHONUTF8=1 python -m unittest tests.test_reading_improvement`.

### The sound sorter (landing page)
- `SoundSorterSection` on the home page is an isometric machine that acts out the scoring for four readings of "The dog ran." Its sentence, readings and feedback rules are in `frontend/src/components/landing/soundSorter/model.ts`, checked against `generate_feedback`. If the thresholds in `phoneme_feedback_formatter.py` or `WordBadge.tsx` change, change them there too.
- The art is generated. `node scripts/anatomy/sound-sorter/build.mjs` (from `/frontend`) draws it with the anatomy kit in `scripts/anatomy/kit` and writes `art.generated.ts` and `sorter.generated.css`. Rerun it after editing `model.ts` (each reading's blocks are drawn ahead of time), `build.mjs` or `sound-sorter.css`. `--audit` proves the geometry, and `out/sound-sorter-light.html` is a standalone page for review.
- `live.ts` moves it. Every pose is a function of the time since a reading started. The figure loads lazily (about 60 KB gzipped) once the section is near, so the prerendered home page doesn't carry it.

## Database Schema

**MySQL (prod) / SQLite (dev)** with Alembic migrations

Key relationships:
- `users` → `sessions` (1:many) → `feedback_entries` (1:many)
- `sessions` → `activities` (1:1)

Try mode (`/try`) adds one `users` row per browser on its first accepted reading, with `is_guest = 1`, username `guest-<uuid>` and no email or password (`crud/guest_users.py`, id kept in `frontend/src/services/guestId.ts`). Signing up from that browser, by email or Google, turns the row into the account, so a person counts once. Count real accounts with `WHERE is_guest = 0`. Tests: `python -m unittest tests.test_guest_users tests.test_guest_router`.

## Common Patterns

### Adding a New Practice Mode

1. Create `backend/core/modes/my_mode.py` inheriting `BaseMode`:
```python
from .base_mode import BaseMode

class MyMode(BaseMode):
    def get_feedback_and_next_sentence(self, attempted_sentence, analysis, phoneme_assistant, session):
        # Load prompt
        prompt = phoneme_assistant.load_prompt("core/gpt_prompts/my_mode_prompt_v1.txt")

        # Call GPT with context
        response = phoneme_assistant.query_gpt(conversation_history)

        # Return JSON
        return {
            "next_sentence": "...",
            "feedback": "...",
            "encouragement": "..."
        }
```

2. Create GPT prompt in `core/gpt_prompts/my_mode_prompt_v1.txt`
3. Update `routers/ai.py` to route `activity_type` to new mode class
4. Add frontend component in `components/practice/` (or reuse `BasePractice.tsx`)

### Testing Strategy

Tests are organized by processing layer:
- **`tests/extraction/`** - Phoneme extraction only (audio → IPA phonemes)
- **`tests/analysis/`** - Full pipeline (pre-extracted phonemes + sentence → PER analysis)
- **`tests/gpt/`** - GPT prompt/response validation
- **`tests/system/`** - End-to-end with real audio files

Each test folder has a README with file format specs.

Test JSON format example:
```json
{
  "sentence": "The cat sat.",
  "client_phonemes": [["ð", "ə"], ["k", "æ", "t"], ["s", "æ", "t"]],
  "expected_output": {...}
}
```

## Configuration

### Environment Variables
- `USE_ONNX_BACKEND=true` (default) - Use ONNX for 2-3x faster inference
- `OPENAI_API_KEY` - Required for GPT feedback
- `DATABASE_URL` - MySQL connection string (prod)
- `VITE_API_URL` - Frontend API base URL

#### Scoring and audio flags
`WWAI_*` flags read in `core/`. The speechocean762 benchmark (`backend/tests/benchmark/README.md`)
decided the defaults below. Falsy values are `0`, `false`, `no` and `off`, and the kill switches
take `1`, `true`, `yes` or `on`. Each accepted change has one, so the original behaviour can still be measured.
- `WWAI_GT_ANCHORED_ALIGNMENT` (default on) - Align phonemes against the expected words, with the ASR transcript only as a hint. A falsy value restores the legacy ASR-driven alignment.
- `WWAI_LEGACY_WORD_SCORING` (default off) - Kill switch for word scoring v2, which scores each word against its closest CMUdict pronunciation and forgives up to three stray phonemes at each edge, unless the ASR heard a different word that fits the sounds ("sit" for "it"). A truthy value goes back to primary-G2P scoring with every insertion counted.
- `WWAI_LEGACY_FEEDBACK` (default off) - Kill switch for the spoken-feedback changes. By default a word is corrected only when at least three of its sounds were wrong (`is_clear_mistake` in `core/phoneme_feedback_formatter.py`), the feedback names the word the focus sound came from, and with no clear mistake the child hears "Keep practicing!" (or "Great job!" when sentence PER is 0.2 or less). A truthy value restores the PER >= 0.4 cutoff, the old naming and the old fallback. Every word record carries `clear_mistake`, but the practice screen still colours words by PER (`WordBadge.tsx`).
- `WWAI_LEGACY_SENTENCE_CLEANING` (default off) - `clean_sentence` keeps apostrophes inside words ("it's" and "didn't" are in CMUdict, "its"-style spellings like "didnt" are not) and drops double quotes, colons, semicolons and dashes. A truthy value restores the old cleanup, which stripped every apostrophe.
- `WWAI_REQUIRE_ASR_WORDS` (default off) - On the anchored path a reading is scored even when the ASR heard nothing, as long as the phoneme model heard at least 30% of the expected phonemes (`MIN_PHONEME_COVERAGE` in `core/process_audio.py`). A truthy value brings back the old requirement of two ASR words and two phoneme groups.
- `WWAI_SINGLE_PREPROCESS` and `WWAI_SOFT_QUALITY_GATES` (default on) - Preprocess the audio once instead of twice, and use the robust SNR measurement with soft quality warnings. A falsy value turns each off. Both change the audio the models receive, so the benchmark keeps a separate cache for each setting.
- `WWAI_PHONEME_NORMALIZATION` (default off) - Rewrites recognized ʧ/ʤ to tʃ/dʒ while G2P keeps the ligatures, so every CH and JH word reads as an error. Known affricate mismatch, and the benchmark rejected it.
- `WWAI_WEIGHTED_PER` (default off) - No effect on server scoring with GT-anchored alignment, since word scoring computes plain PER itself.

### Client-Side ML
- Enabled per-user in `user_settings.use_client_phoneme_extraction`
- Requires 4GB+ RAM and WebAssembly support

## Important Patterns & Conventions

### Backend
- Use `PhonemeAssistant.load_prompt()` to load GPT prompts (auto-appends SSML instructions)
- Always validate GPT responses with `extract_json()` in `PhonemeAssistant`
- Phonemes are always in IPA format from wav2vec2-TIMIT-IPA model
- Audio must be preprocessed to 16kHz, mono before extraction

### Frontend
- All API calls go through `src/api.ts`
- Use `useAudioTransport` hook for WebSocket/SSE abstraction
- Follow `DESIGN.md` for colors, type, shapes, depth and components
- Use CSS variables for colors (oklch color space)
- Practice components should handle streaming responses progressively

### Database
- Always create Alembic migrations for schema changes
- Use Pydantic schemas for API validation
- Session state is stored in `activity_settings` JSON field

## Troubleshooting

- **Model loading fails**: Check RAM (4GB+ required), verify HuggingFace Hub access. **Do NOT reach for `USE_ONNX_BACKEND=false`** — see the next entry.
- **⚠️ The PyTorch fallback silently loads a grapheme model.** `USE_FAST_MODELS`
  defaults to `True`, so a bare `PhonemeExtractor()` loads
  `facebook/wav2vec2-base-960h` — a **character** ASR model that emits English
  letters, not IPA. Those letters are then scored against IPA ground truth, so
  essentially everything reads as an error. Two paths reach it:
  `USE_ONNX_BACKEND=false`, and the `except` in `phoneme_assistant.py` that
  falls back to `PhonemeExtractor()` when ONNX loading throws. Either way you
  get one `[WARN]` line and then silently garbage feedback until restart.
  If you must use the PyTorch path, pass `use_fast_model=False` explicitly or
  set `USE_FAST_MODELS=false`.
- **WebSocket disconnects**: Check nginx config for WebSocket support (`proxy_buffering off`), verify CORS origins
- **High PER despite good pronunciation**: Validate ground truth with `grapheme_to_phoneme()`, check audio quality (16kHz, low noise)
- **GPT malformed JSON**: Check prompt includes output schema, use `extract_json()`, log full response

## Key Files Reference

| Purpose | Location |
|---------|----------|
| API client | `frontend/src/api.ts` |
| Main pipeline | `backend/core/phoneme_assistant.py` |
| WebSocket handler | `backend/routers/ai.py` |
| Audio processing | `backend/core/process_audio.py` |
| Client ML | `frontend/src/services/phonemeExtractor.ts` |
| DB models | `backend/models/` |
| Pydantic schemas | `backend/schemas/` |
| Design system (visual rules, tokens) | `DESIGN.md` |
| Product context (users, commitments) | `PRODUCT.md` |
| Vercel config (deploys, redirects, headers) | `frontend/vercel.json` |

## Glossary

- **IPA**: International Phonetic Alphabet (standard phoneme notation)
- **PER**: Phoneme Error Rate (0.0-1.0, lower is better)
- **TTS**: Text-to-Speech audio generation
- **ONNX**: Optimized model format (2-3x faster inference)
- **SSE**: Server-Sent Events (unidirectional streaming, WebSocket fallback)
