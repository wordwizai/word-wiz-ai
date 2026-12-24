# Word Wiz AI

A free web app that helps children learn to read. A child reads a sentence aloud, the FastAPI backend turns it into IPA phonemes and scores each sound, and the React frontend shows and speaks the feedback.

`PRODUCT.md` says who it serves and what it promises. `DESIGN.md` is the authority on anything visual.

## Commands

Backend, from `backend/` (on Windows, use `venv/Scripts/python.exe` and set `PYTHONUTF8=1`):

- Dev server: `python dev_server.py` (local seeded SQLite, `--reset` to reseed). Recording audio still makes billed OpenAI and Google calls.
- One test file: `python -m unittest tests.test_phonics_mode`
- Scoring regression suite: `python -m unittest tests.regression.test_regression`

Frontend, from `frontend/`:

- `npm run dev`, `npm test`, `npm run lint`, `npm run typecheck`
- Lint and typecheck already report errors on `main`, and the build runs neither. Check that you added none.

## Gotchas

- **`backend/.env` points at the shared RDS database.** `python main.py` and every `alembic` command use it. Set `DATABASE_URL` to a SQLite file before running either one locally.
- **Schema changes need an Alembic migration.** `create_all()` never adds columns to an existing table, and deploys don't run migrations. Bruce runs them on production.
- **Fast-model trap.** `USE_ONNX_BACKEND=false`, or a failed ONNX load, falls back to a model that outputs English letters instead of IPA, so nearly every word scores as wrong with only a `[WARN]` line in the log. If you need the PyTorch path, also set `USE_FAST_MODELS=false`.
- **Pushing to `main` deploys the frontend** to wordwizai.com. The backend deploys separately, so ship it first when a change needs both. See `docs/DEPLOYMENT.md`.
- **This repo is public.** Keep hosts, keys and connection details out of it.
- Try-mode visitors have rows in `users` too. Count real accounts with `is_guest = 0`.
- `implementation_guides/` and `docs/superpowers/` are old plans, and parts are out of date. Trust the code over them.
- Read `docs/SEO.md` before changing meta tags, `index.html`, prerendering or `robots.txt`.
