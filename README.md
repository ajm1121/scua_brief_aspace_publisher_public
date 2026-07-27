# ArchivesSpace Resource Publisher

A Python toolkit for reviewing and updating ArchivesSpace collection-level resource records before publication. It includes an interactive CLI, an experimental browser UI, optional Annif subject/agent suggestions, Alma inventory sync tools, and Archives West / MARC external publishing.

## Project Structure

```
scua_brief_aspace_publisher_public/
├── main.py                          # CLI entry point
├── core/                            # ArchivesSpace API, events, external publishing
│   ├── aspace_client.py
│   ├── event_creator.py
│   └── external_publisher.py
├── processors/                      # One module per review step (+ Annif / inventory)
│   ├── title_processor.py
│   ├── call_number_processor.py
│   ├── extent_processor.py
│   ├── subject_processor.py         # Dictionary or Annif mode
│   ├── agent_processor.py           # Standard or Annif mode
│   ├── instance_processor.py
│   ├── date_processor.py
│   ├── language_processor.py
│   ├── status_processor.py
│   ├── ead_processor.py
│   ├── annif_client.py              # Annif REST client
│   ├── mllm_subject_helper.py       # Legacy/experimental helpers
│   ├── external_publishing_processor.py
│   └── inventory_sync_processor.py  # Post-publish Alma sync menu
├── templates/
│   ├── note_templates.py
│   └── rights_templates.py
├── utils/
│   ├── formatters.py
│   ├── validators.py
│   ├── publishing_helpers.py        # Finding aid author/date on publish
│   ├── logging_utils.py
│   ├── ark_manager.py
│   └── progress_manager.py          # Mid-run progress backups
├── inventory_sync/                  # Alma ↔ ArchivesSpace tools (see inventory_sync/README.md)
├── web/                             # Experimental Flask UI (see web/README.md)
├── samples/                         # Templates and sample data
├── data/                            # Runtime data (arks.csv; gitignored)
├── login_materials/                 # Session token written at login
├── tests/                           # Standalone test/debug scripts
├── docs/                            # Annif setup docs
├── env.example                      # Copy to .env
├── requirements.txt
├── event.json
├── PUBLISHING_PUBLIC.md             # Notes on the public release tree
└── LICENSE
```

## Getting Started

### Prerequisites

- Python 3.7 or higher
- ArchivesSpace API access
- Optional: Alma API access (inventory sync), Annif Docker stack (AI subjects/agents), external publishing URLs (Archives West / MARC)

### Documentation

- **Annif overview**: [`docs/ANNIF_INTEGRATION.md`](docs/ANNIF_INTEGRATION.md)
- **Annif setup**: [`docs/GETTING_STARTED_WITH_ANNIF.md`](docs/GETTING_STARTED_WITH_ANNIF.md)
- **Inventory sync tools**: [`inventory_sync/README.md`](inventory_sync/README.md)
- **Web UI**: [`web/README.md`](web/README.md)
- **External publishing service** (Archives West / OCLC MARC): [uoregon-libraries/aspace_publisher](https://github.com/uoregon-libraries/aspace_publisher)

### Installation

1. **Clone or download** the project.

2. **Configure credentials** (all auth uses `.env` — no separate config file):
   ```bash
   cp env.example .env
   ```
   Edit `.env` and set at least:
   - `AS_BASE_URL`, `AS_USERNAME`, `AS_PASSWORD`
   - Optionally `ALMA_BASE_URL`, `ALMA_API_KEY` for inventory sync
   - Optionally `AS_PUB_AUTH_URL`, `AS_PUB_ARCHIVES_WEST_URL`, `AS_PUB_MARC_URL` for external publishing
   - Optionally Annif settings (`SUBJECT_PROCESSOR_MODE`, `AGENT_PROCESSOR_MODE`, `ANNIF_*`) — see `env.example`

3. **Set up ARK identifiers** (needed for EAD location generation):
   ```bash
   mkdir -p data
   cp samples/arks.csv.example data/arks.csv
   ```
   Add one ARK per line **without** the `ark:/` prefix (example: `80444/xv340627`).

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   (`requests`, `python-dotenv`, `flask`)

### Running the CLI

```bash
python main.py
```

The application will:

1. Log into ArchivesSpace using credentials from `.env` (session saved under `login_materials/current_sess.txt`)
2. Ask for a resource ID
3. Offer to restore from a progress backup if one exists
4. Warn if the resource tree has children or is already published
5. Show a **processor selection** menu (run all, or a subset)
6. Walk through the selected review steps, saving progress after each
7. Prompt to save, publish, run external publishing, and/or inventory sync
8. Ask whether to process another collection

#### Processor selection

After the resource loads:

| Input | Behavior |
|-------|----------|
| `0`, Enter, or `all` | Run all processors |
| `1,4,5` (example) | Run only those processors, in normal order |

#### Processors (in order)

| # | Label | What it does |
|---|--------|--------------|
| 1 | Title | Main title, finding aid title, filing title (smart personal-name filing titles) |
| 2 | Call number | Identifier fields (`id_0`–`id_3`) |
| 3 | Extent | Physical extent statements |
| 4 | Notes | Required notes, templates, summary, optional restart |
| 5 | Subjects | Review/add subjects (dictionary CSV, or Annif if enabled) |
| 6 | Agents | Review agents; optionally publish unpublished ones (or Annif suggestions) |
| 7 | Instances | Containers / top containers |
| 8 | Dates | Creation/bulk dates and expressions |
| 9 | Language/script | Finding aid language and script |
| 10 | Repository processing note | Free-text processing note |
| 11 | Finding aid status | Controlled vocabulary |
| 12 | Rights statements | Default rights templates |
| 13 | EAD ID | EAD ID and location with ARK assignment/verification |

Notes review, rights statements, and repository processing note live in `main.py` / `templates/`; the rest are dedicated modules under `processors/`.

### Web interface (experimental)

```bash
python web/app.py
```

Open **http://127.0.0.1:5002**. Supports login, load/save, many field edits, Archives West / MARC publish, and inventory sync. Notes are largely read-only in the UI — use the CLI for full note review. See [`web/README.md`](web/README.md).

Optional `.env`: `FLASK_PORT`, `FLASK_SECRET_KEY`, `FLASK_DEBUG`.

## What the Toolkit Does

### Core record review

- **Titles**: Main, finding aid, and filing titles with personal-name filing suggestions (e.g. “John Smith papers” → “Smith (John) papers”)
- **Dates, extents, call numbers, language/script, finding aid status**
- **EAD ID and location**: ARK pool in `data/arks.csv`, suggestion when blank, return unused ARKs, placeholder detection, always verify location
- **Repository processing note**

### Notes and rights

- Required notes checked: abstract, accessrestrict, prefercite, processinfo, userestrict, arrangement, acqinfo
- Additional templates available: bioghist, scopecontent, physdesc, and related note builders
- Full content display, template overwrite options for access/use restrictions, end-of-review summary and restart
- Malformed-note cleanup before save (including abstract singlepart structure)
- Rights statement templates

### Linked records

- **Subjects**: Dictionary mode (`samples/subject_dictionary.csv`) or **Annif** mode (`SUBJECT_PROCESSOR_MODE=annif`)
- **Agents**: Standard review/publish, or **Annif** suggestions (`AGENT_PROCESSOR_MODE=annif`)
- **Instances**: Top container review and editing

### Publishing and events

- Save to ArchivesSpace; optional publish with finding aid author/date updates (`utils/publishing_helpers.py`)
- **Scripted revision** event after successful save/publish
- **Archives West** and **MARC** external publishing via the campus [AspacePublisher](https://github.com/uoregon-libraries/aspace_publisher) service (Go/Echo endpoints for EAD upload and OCLC MARC). Point `AS_PUB_*` in `.env` at that service’s auth, EAD upload, and MARC URLs
- Events for EAD published/revised and MARC published/revised
- **AI subjects/agents** event when Annif URIs were added during the run

### Progress recovery

After each processor, state is written under `progress_backups/`. On the next run for the same resource ID, you can restore and continue.

### Inventory sync (Alma)

After publishing (CLI or web), you can run Alma ↔ ArchivesSpace tools:

| Tool | Purpose |
|------|---------|
| 1 | Match top-container barcodes → Alma; write `ils_item_id` / `ils_holding_id` |
| 2 | Create/update Alma item descriptions from ArchivesSpace (incl. boundwiths) |
| 3 | Delete Alma items with no matching ArchivesSpace top container |
| 4 | Same scan as 3, **report only** (`summary_report.csv`) |
| 5 | Create Alma suppressed bib + holdings for a boundwith top container |
| 6 | Update Alma 866 holding note from ArchivesSpace publish status |
| 8 | Sequence: **1 → (5s wait) → 2 → 6** |

Tools 1–4 and 6 use the current resource ID automatically; tool 5 prompts for a top container ID. Details and standalone usage: [`inventory_sync/README.md`](inventory_sync/README.md).

Prerequisite for sync: MARC should already be in Alma so the resource’s `user_defined.string_2` (MMS) is populated.

### Annif (optional)

With a local Annif Docker stack and `.env` set to Annif mode, subjects and agents can be suggested from finding-aid text. See the docs under `docs/` and the Annif section of `env.example`.

## How It Works

### Architecture

- **`core/`** — API client (login, GET/POST, session file), external publisher, event creation
- **`processors/`** — Interactive review steps; Annif client; inventory sync menu runner
- **`templates/`** — Note and rights builders
- **`utils/`** — Formatting, validation, ARKs, progress backups, publishing field helpers, logging

### Typical workflow

```text
Login (.env) → resource ID → optional progress restore
  → processor selection (1–13)
  → save? → publish? → scripted revision event
  → Archives West / MARC? → publish events
  → inventory sync? (tools 1–6 or sequence 8)
  → processing_log.csv → another collection?
```

## Usage Notes

### Processing a collection

1. Ensure `.env` and `data/arks.csv` are set up
2. `python main.py`
3. Enter the resource ID
4. Optionally select processors (or run the full tool)
5. Follow prompts; save and publish when ready
6. Optionally run external publishing and/or inventory sync

### Publishing field updates

On publish:

- **Finding aid author**: blank → “Finding aid prepared by staff”; else appends “, updated by staff” if not already present
- **Finding aid date**: blank → current year; else appends “; current_year” if missing

### ARK management

- Copy `samples/arks.csv.example` → `data/arks.csv` and add your ARKs
- Used ARKs are removed from the CSV; declined suggestions are returned
- EAD location is always verified, even when EAD ID is confirmed

## Testing

Standalone scripts under `tests/` (not a formal pytest suite). Examples:

```bash
python tests/test_event_creation.py
python tests/test_ark_functionality.py
python tests/test_note_validation.py
python tests/test_publishing_fields.py
python tests/test_inventory_sync_integration.py
```

See [`tests/README.md`](tests/README.md) for the full list. Some tests need a live ArchivesSpace session and sample data under `samples/`.

## Development

### Adding a processor

1. Add a module under `processors/`
2. Import and register it in the `processors` list in `main.py` (`resource_update`)
3. Keep the `(record, optional_uris)` return pattern if you need Annif-style event tracking

### Adding templates or utilities

Follow existing patterns in `templates/` and `utils/`.

## Support

1. Check terminal error messages
2. Review processor modules and `samples/` for expected shapes
3. For Annif, confirm Docker and `ANNIF_BASE_URL` / project IDs
4. For inventory sync, confirm Alma keys and that `user_defined.string_2` is set

## License

Developed for Special Collections and University Archives at the University of Oregon Libraries. Released under the **MIT License** — see [`LICENSE`](LICENSE).

---

This application requires ArchivesSpace API access and appropriate permissions. Do not commit `.env`, real `data/arks.csv`, or session files.
