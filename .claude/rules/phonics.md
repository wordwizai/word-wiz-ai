---
paths:
  - "frontend/src/data/phonics*"
  - "frontend/src/components/{phonics,classes}/**"
  - "frontend/src/{hooks,lib,pages}/{usePhonics,phonics,PhonicsPath}*"
  - "backend/**/*phonics*"
  - "backend/**/*assignment*"
---

# Phonics path

- The backend can't see the frontend's data. After editing `phonicsPatterns.ts` or `phonicsCurriculum.json`, run `python scripts/export_phonics_data.py` from `backend/`, commit the JSON and redeploy the backend. `tests.test_guest_router` fails while it is stale.
- Assignment status is worked out from sessions every time. Don't store it.
- The child's path lives at `/practice/phonics` so the prerender step skips it. `/phonics` is reserved for a public page.
