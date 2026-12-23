# Usage stats

`backend/scripts/usage_stats.py` counts accounts, active readers, words read and
weekly return the same way every time. Use it before quoting a usage number.

```bash
cd backend
python scripts/usage_stats.py                               # local dev database (dev/dev.db)
python scripts/usage_stats.py --live                        # DATABASE_URL, i.e. production
python scripts/usage_stats.py --live --exclude 252          # leave out test accounts by user id
python scripts/usage_stats.py --live --tz America/Los_Angeles --weeks 12 --json
```

On the server, once the script has been deployed:
`docker compose exec backend python scripts/usage_stats.py --live`.

It never writes. SQLite files are opened read-only and MySQL sessions are set to
READ ONLY, so the database itself refuses. Without `--live` it never looks at
`DATABASE_URL`. The output is counts only.

## What the numbers mean

| Number | Definition |
|---|---|
| Real accounts | `users` rows with `is_guest = 0`. Someone who used `/try` and then signed up from that browser is one account. |
| Guest rows | Browsers that had a reading accepted on `/try` without signing up (the code that counts them is from October 8, 2026). Never part of any other number. |
| Started a session | Real accounts that opened at least one practice activity. |
| Read at least one sentence | Real accounts with at least one reading. This is the honest "children who have read with Word Wiz". |
| Teachers / students | Real accounts that own a class / have joined one. There is no role column, so a teacher who never made a class isn't counted here. |
| Reading | One row in `feedback_entries`: a recording that was scored and saved. |
| Active reader | A real account with at least one reading in the period. Opening a session without reading doesn't count. |
| Words read | Words in the sentences of those readings, the same count the dashboard shows. Reading a sentence twice counts twice. |
| New (weekly) | Readers whose first reading ever was that week. |
| Returned (weekly) | That week's readers who also read the week after. Blank until that following week is over. |
| Read again the following week | `returned` divided by `readers`, added up over the finished weeks in the table. |
| Signups (weekly) | Real accounts by `signed_up_at`. Blank for weeks before dates were recorded. The first dated week is partial. |

Weeks run Monday to Sunday in `--tz` (UTC by default).

## What they don't mean

- An account is not a family. Each student in a class has their own account.
- Words read counts the words on the page, not the words read correctly.
- `/try` readings aren't saved, so they are missing from readers and words read.
- Test accounts count unless you pass their ids to `--exclude`. User 252 is one
  (`growth-agent/data/2026-10-06-vercel-and-signups.md`).

## Signup dates

`users` had no signup date until migration `e5c2d7f9a031` added `signed_up_at`.
It is empty for guests and for every account made before the migration ran. The
script works before and after it. Older accounts can only be dated roughly, by
their first session, and some never started one, so nothing is backfilled.

Run the migration before deploying the backend that comes with it. The new code
reads the column on every login, so without it sign-in fails.
`scripts/deploy-backend.sh` stops and says so when a deploy brings in a new migration.

## The home page claim

"380+ families and teachers have signed up" (`frontend/src/pages/LandingPage.tsx`)
is typed in by hand. Compare it with **Real accounts**, less test accounts.
