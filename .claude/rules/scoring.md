---
paths:
  - "backend/core/**/*.py"
  - "backend/tests/benchmark/**"
  - "backend/tests/regression/**"
  - "frontend/src/components/WordBadge.tsx"
  - "frontend/src/components/landing/soundSorter/**"
  - "frontend/scripts/anatomy/sound-sorter/**"
---

# Scoring

- Judge a scoring change with the accuracy benchmark (`backend/tests/benchmark/README.md`) as well as the regression suite. `BENCHMARK.md` records what was accepted and why.
- A false correction hurts a child more than a missed mistake, so precision comes first.
- Give each accepted scoring change a `WWAI_*` switch that restores the old behavior, so it can still be measured. Each switch is documented where the code reads it.
- Leave `WWAI_PHONEME_NORMALIZATION` off. It rewrites ʧ/ʤ to tʃ/dʒ on the recognized side only, so every CH and J word reads as an error. The benchmark rejected it.
- `WWAI_WEIGHTED_PER` has no effect on server scoring while alignment is anchored to the sentence, which is the default.
- Spoken feedback text comes from `phoneme_feedback_formatter.py`, not GPT.
- The feedback thresholds there and the color thresholds in `WordBadge.tsx` are copied in the landing page's `soundSorter/model.ts`. Change them together. Spoken corrections use `is_clear_mistake` and word colors use PER, so the two can differ on purpose.
- After editing `model.ts`, `build.mjs` or `sound-sorter.css`, run `node scripts/anatomy/sound-sorter/build.mjs --audit` from `frontend/` to regenerate the art.
