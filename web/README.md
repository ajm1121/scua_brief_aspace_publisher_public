# ArchivesSpace Resource Publisher — Web Interface (Experimental)

A local browser-based UI for parts of the Resource Publisher workflow. It is intended for users who prefer a web interface over the command line. **It does not replace or change the CLI** (`python main.py`).

## Running the web interface

1. From the project root, install dependencies if needed:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `env.example` to `.env` and set at least `AS_BASE_URL`, `AS_USERNAME`, `AS_PASSWORD`.
3. Start the web app:
   ```bash
   python web/app.py
   ```
4. Open **http://127.0.0.1:5002** in your browser (or the port shown in the terminal).

Optional in `.env`:

| Variable | Purpose |
|----------|---------|
| `FLASK_PORT` | Port (default: `5002`) |
| `FLASK_SECRET_KEY` | Session cookie secret (set for shared/production use) |
| `FLASK_DEBUG` | Set to `true` for Flask debug mode |

## What the web UI supports

- **Login** — ArchivesSpace (form and/or `.env`)
- **Load resource** — Resource ID (and optional repository ID)
- **View** — Title, EAD ID, level, publish status, subject/agent counts
- **Edit**
  - Title / finding aid title / filing title
  - Call number identifiers (`id_0`–`id_3`)
  - Extents (add/remove)
  - Dates (add/remove)
  - Finding aid status
  - Language and script
  - Repository processing note
  - EAD ID and location
- **Notes** — Read-only summary (use the CLI or ArchivesSpace for full note review)
- **Save** — POST the updated resource back to ArchivesSpace
- **External publishing** — Publish to Archives West; create/update MARC. Calls the [AspacePublisher](https://github.com/uoregon-libraries/aspace_publisher) service; set `AS_PUB_AUTH_URL`, `AS_PUB_ARCHIVES_WEST_URL`, and `AS_PUB_MARC_URL` to that service’s endpoints. Successful runs create the matching ArchivesSpace events (EAD / MARC published or revised)
- **Inventory sync** — Tools **1–6**, or **Run sequence (1, 2, 6)**. Requires Alma settings in `.env` and the `inventory_sync/` package. See [`../inventory_sync/README.md`](../inventory_sync/README.md)

Not all CLI processors are available in the UI (for example full interactive notes, Annif subject/agent flows, and rights statements). Prefer `python main.py` for the complete publish-prep path.

## Security

- Binds to `127.0.0.1` by default (local only)
- Passwords go to your ArchivesSpace instance and are kept in the server session for the browser session only
- For shared or production use, run behind HTTPS and set a strong `FLASK_SECRET_KEY`
