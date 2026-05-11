# Push this folder to GitHub

**Pushing** requires your GitHub account and a new empty repository.

1. On GitHub: **New repository** (no README or license if you want a clean first push from here).
2. In this directory:

```powershell
git branch -M main
git remote add origin https://github.com/YOUR_ORG/YOUR_REPO.git
git push -u origin main
```

Replace `YOUR_ORG/YOUR_REPO` with your real path. Use SSH if you prefer (`git@github.com:...`).

If `git remote add` fails because `origin` already exists:

```powershell
git remote set-url origin https://github.com/YOUR_ORG/YOUR_REPO.git
```
