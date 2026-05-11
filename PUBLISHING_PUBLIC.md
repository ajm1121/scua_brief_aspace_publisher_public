# Public GitHub release (sanitized tree)

This folder was prepared as a **clean publishable copy** of the ArchivesSpace brief/resource publisher: no prior Git history from a private working repository, and no local secrets shipped in the tree.

## What was excluded when syncing

- `.git` (start fresh history on GitHub)
- `scripts/` (the sync script lives only in the private repo)
- `login_materials/` (credentials live in `.env` only; see `login_materials/README.md` here)
- `docs/archive/` (internal or historical notes)
- `.env`, `.session` (never copy; keep them gitignored)
- `venv` / `.venv`, `__pycache__`
- `data/arks.csv` (use `samples/arks.csv.example` locally)
- Several operational filenames under `inventory_sync/` (IDs and Alma payload samples)

## What was scrubbed in text

Automated substitutions replace common institution hostnames and usernames with generic examples. **Re-run a leak check** after every sync (see `PUBLISH_SCAN_RESULTS.txt`).

## Before your first `git push`

1. Open this folder **alone** in a new editor window and skim every `.md` file once more for real hostnames or internal URLs.
2. Run the searches in `PUBLISH_SCAN_RESULTS.txt`.
3. Follow **[GITHUB_PUSH.md](GITHUB_PUSH.md)** to add `origin` and push. If this folder has no Git metadata yet:

   ```powershell
   git init
   git add .
   git commit -m "Initial public release"
   git branch -M main
   git remote add origin https://github.com/YOUR_ORG/YOUR_REPO.git
   git push -u origin main
   ```

Do **not** add `.env` or real `data/arks.csv` unless your policies explicitly allow publishing that content.
