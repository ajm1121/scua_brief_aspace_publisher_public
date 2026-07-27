# Login materials

This directory holds the ArchivesSpace **session token** written at login (`current_sess.txt`). It is created automatically by the CLI (`main.py`) and used by inventory sync scripts that look for a session file.

**Credentials are not stored here.** Copy `env.example` to `.env` in the project root and set:

- `AS_BASE_URL`, `AS_USERNAME`, `AS_PASSWORD`
- Optionally `ALMA_*` and `AS_PUB_*` for inventory sync and external publishing

Do not commit `.env` or `current_sess.txt`.
