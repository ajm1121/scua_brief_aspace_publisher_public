# ArchivesSpace Resource Publisher — Web Interface (Experimental)

A local browser-based UI for the Resource Publisher workflow. It is intended for users who prefer a web interface over the command line. **It does not replace or change the command-line tool.**

## Running the web interface

1. From the project root, install dependencies if needed:
   ```bash
   pip install -r requirements.txt
   ```
2. (Optional) Copy `env.example` to `.env` and set `AS_BASE_URL`, `AS_USERNAME`, `AS_PASSWORD` so the login form can be pre-filled or used without typing credentials each time.
3. Start the web app:
   ```bash
   python web/app.py
   ```
4. Open **http://127.0.0.1:5002** in your browser (or the port shown in the terminal).

Optional in `.env`:

- `FLASK_PORT` — Port for the web app (default: 5002).
- `FLASK_SECRET_KEY` — Secret key for session cookies (set in production).
- `FLASK_DEBUG` — Set to `true` for debug mode.

## What the web UI does today

- **Login** — Connect to ArchivesSpace (credentials can come from the form or from `.env`).
- **Load resource** — Enter a resource ID (and optional repository ID) and load the record.
- **View** — See collection information (title, EAD ID, level, publish status, subject/agent counts).
- **Edit** — Update:
  - **Title** — Title, finding aid title, finding aid filing title
  - **Call number / Identifier** — id_0, id_1, id_2, id_3
  - **Extent** — Number, type, container summary, portion (add/remove multiple)
  - **Dates** — Expression, begin, end, label, type (add/remove multiple)
  - **Finding aid status** — Preliminary / Complete / New materials received
  - **Language & script** — Finding aid language and script codes
  - **Repository processing note** — Free text
  - **EAD ID & location** — EAD ID and EAD location URL
- **Notes** — Read-only summary of existing notes (edit notes in the CLI or in ArchivesSpace).
- **External publishing** — Buttons to **Publish to Archives West** and **Create/update MARC record**. Requires `AS_PUB_AUTH_URL`, `AS_PUB_ARCHIVES_WEST_URL`, and `AS_PUB_MARC_URL` in `.env`. Successful publishes create the appropriate events (EAD published/revised, MARC published/revised) in ArchivesSpace.
- **Inventory sync** — Run Alma/ArchivesSpace inventory tools: choose a tool (1–6) and click **Run selected tool**, or click **Run sequence (1, 2, 6)** to run tools 1, 2, and 6 in order. Requires the `inventory_sync` directory and Alma configuration.
- **Save** — Post the full updated record back to ArchivesSpace.

## Security

- The app binds to `127.0.0.1` by default (local only).
- Passwords are sent to your ArchivesSpace instance and are stored in the server session only for the duration of your browser session.
- For shared or production use, run behind HTTPS and set a strong `FLASK_SECRET_KEY`.
