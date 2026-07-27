# Public GitHub release (sanitized tree)

This repository is a **publishable copy** of the ArchivesSpace brief/resource publisher: no private working-repo history, and no local secrets shipped in the tree.

## What is excluded or gitignored

Typical exclusions (see `.gitignore` and your sync process):

- `.env`, session files (`.session`, `login_materials/current_sess.txt`)
- `venv` / `.venv`, `__pycache__`
- `data/arks.csv` (use `samples/arks.csv.example` locally)
- Operational/runtime files under `inventory_sync/` (error logs, summary reports, Alma payload samples)
- Internal-only docs that may live only in a private source tree

`login_materials/` in this public tree contains a short README only — credentials live in `.env`.

## What was scrubbed in text

Institution hostnames and usernames are replaced with generic examples in shipped templates (for example `env.example`). Re-check markdown and config samples before each public push.

## Before your first push (or after refreshing the public tree)

1. Skim every `.md` file for real hostnames or internal URLs.
2. Confirm `.env` and real ARK pools are not staged.
3. Initialize or update remotes as needed:

   ```powershell
   git init
   git add .
   git commit -m "Initial public release"
   git branch -M main
   git remote add origin https://github.com/YOUR_ORG/YOUR_REPO.git
   git push -u origin main
   ```

Do **not** add `.env` or a real `data/arks.csv` unless your policies explicitly allow publishing that content.

## Related docs in this tree

- Root setup and CLI: [`README.md`](README.md)
- Inventory sync: [`inventory_sync/README.md`](inventory_sync/README.md)
- Web UI: [`web/README.md`](web/README.md)
- Annif: [`docs/ANNIF_INTEGRATION.md`](docs/ANNIF_INTEGRATION.md), [`docs/GETTING_STARTED_WITH_ANNIF.md`](docs/GETTING_STARTED_WITH_ANNIF.md)
