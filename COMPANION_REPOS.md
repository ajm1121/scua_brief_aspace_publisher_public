# Companion repositories

This repository (**ArchivesSpace brief / resource publisher**) is meant to work alongside other local or published projects:

- **`uo_archivesspace_annif_toolkit`** — shared documentation, Docker-oriented Annif workflows, and cross-repo guidance. Canonical narrative: `docs/COMPANION_REPOS.md` inside that repo.
- **Subject / agent suggester** — your published suggester repo (for example a sibling like `scua_subj_suggester_public`) for Annif-assisted headings on related workflows.
- **Annif models / service** — NatLibFi Annif plus your trained projects (often a private Annif repo or a published fork).

## Cursor: one companion repo per window

Opening a **separate Cursor window** per repository keeps Git state and leak checks straightforward when refreshing a sanitized export.

## Where to edit

| Work | Where |
|------|--------|
| Day-to-day development | Private **brief publisher** repo |
| Refresh a **public** checkout of this app | Run the maintainer sync script in your **private** working copy of the same project, then commit in the public folder |
| Cross-repo “how pieces fit” | Toolkit: `uo_archivesspace_annif_toolkit/docs/COMPANION_REPOS.md` |

When the toolkit or suggester is live on GitHub, add their public URLs to this file and to the top-level `README.md` for discoverability.
