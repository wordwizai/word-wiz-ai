# Deployment

The frontend and backend ship separately. If a change touches both, deploy the
backend first so the new frontend never calls a route that doesn't exist yet.

## Frontend (Vercel)

Pushing to `main` is the whole deploy. Don't also trigger one from the Vercel
CLI, dashboard or MCP, which builds the same commit twice. The build takes 3 to
4 minutes, and a failed build leaves the last good deployment live. Afterwards,
run `npm run verify:live` from `frontend/`.

The live config is `frontend/vercel.json`, because the project's Root Directory
is `frontend/`. The root `vercel.json` is never read and only mirrors the `git`
block. In that block:

- Only `main` deploys. To get previews for every branch, delete the
  `"**": false` line.
- Use `**`, not `*`. In Vercel's matching `*` doesn't cross `/`, so branches
  like `feat/...` would each get a preview build.
- A plain `"deploymentEnabled": false` turns off `main` too. That was the
  setting from Aug 2025 until Oct 2026, and production quietly went stale.

**Rollback:** use Instant Rollback on the Deployments tab, or
`vercel rollback <deployment-url>`. Vercel then stops assigning the production
domains, so later pushes to `main` build but don't go live. Once the fix is
merged, promote its deployment by hand (`vercel promote <deployment-url>`),
which turns auto-assignment back on.

## Backend (AWS EC2)

`scripts/deploy-backend.sh`, or `/deploy-backend` in Claude Code, deploys,
checks the result and prints the rollback command if something fails. The
script header covers the connection settings, which go in a gitignored
`.env.deploy`. Pass a commit to roll back, or `--check` for a read-only look.

Things to know about the server:

- **Memory is the limit.** The box has about 3.8 GB and idles near 83% used.
  Don't enable anything that loads a second model, notably `WWAI_ASR_FALLBACK`
  (about 1.2 GB), without raising memory first.
- **`restart: no`** means a container that dies stays dead until someone runs
  `docker compose up -d`.
- **The server's `docker-compose.yml` differs from git.** The committed file
  caps the backend at 1.5 GB and 1.3 CPUs. The server has those limits removed.
- TLS certs live in the `letsencrypt` Docker volume, shared by `backend` and
  `nginx`. Uvicorn serves TLS on 8443 and nginx proxies 443 to it.
- `/` returns 404 because there is no root route. Use `/docs` to check that the
  server is up.
