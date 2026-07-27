# Inventory Sync Tools

Alma ↔ ArchivesSpace inventory utilities used after a collection is published (or run standalone). The CLI and web app call these through `processors/inventory_sync_processor.py`; you can also run scripts directly from this directory.

## Prerequisites

1. **`.env` in the project root** with ArchivesSpace and Alma settings:
   - `AS_BASE_URL`, `AS_USERNAME`, `AS_PASSWORD`
   - `ALMA_BASE_URL`, `ALMA_API_KEY`
2. **Valid ArchivesSpace session** — usually from a prior `python main.py` or `python web/app.py` login (`login_materials/current_sess.txt`). Scripts also look for `current_session.txt` in a few relative paths.
3. **MARC already in Alma** for the collection — the resource’s `user_defined.string_2` (MMS ID) should be populated. The interactive menu warns and walks you through this if it is blank.

Shared code: `config.py` (loads `.env`), `functions.py` (ASpace/Alma helpers).

## Tools (menu numbers)

| # | Script | Purpose |
|---|--------|---------|
| **1** | `01_alma_items_ids_into_aspace/ids_to_aspace.py` | Match top-container barcodes to Alma items; write `ils_item_id` and `ils_holding_id` on ArchivesSpace top containers |
| **2** | `02_create_update_aspace_not_in_alma/bound_create_update.py` | Create/update Alma item descriptions from ArchivesSpace top containers (including boundwiths) |
| **3** | `03_delete_alma_not_in_aspace/remove_alma_items_02.py` | **Delete** Alma items that have no matching ArchivesSpace top container (PID search) |
| **4** | `03_delete_alma_not_in_aspace/remove_alma_items_01.py` | Same scan as tool 3, **report only** → `summary_report.csv` (no deletes) |
| **5** | `02_create_update_aspace_not_in_alma/first_bound.py` | Create Alma suppressed bib + holdings for a **boundwith** top container not yet in Alma |
| **6** | `04_holdings_events/holding_note.py` | Update Alma 866 holding note from ArchivesSpace publish status |

Menu extras (CLI / processor only):

| Choice | Behavior |
|--------|----------|
| **7** | Skip inventory sync |
| **8** | Run sequence **1 → wait 5s → 2 → 6** |

When launched from the main app or web UI, tools **1–4 and 6** receive the current resource ID automatically. Tool **5** always prompts for a **top container ID**.

## Typical workflow

After MARC is in Alma and local holdings/items exist:

1. Tool **1** — link Alma IDs onto ArchivesSpace top containers  
2. Tool **2** — align Alma item descriptions with ArchivesSpace  
3. Tool **6** — refresh holding notes  

Use menu option **8** to run that sequence in one go. Tools **3** / **4** are cleanup (delete vs. report). Tool **5** is for special-case boundwith creation.

## Running standalone

From the project root or from `inventory_sync/` (scripts adjust `sys.path` to the parent):

```bash
python inventory_sync/01_alma_items_ids_into_aspace/ids_to_aspace.py [resource_id]
python inventory_sync/02_create_update_aspace_not_in_alma/bound_create_update.py [resource_id]
python inventory_sync/03_delete_alma_not_in_aspace/remove_alma_items_02.py [resource_id]
python inventory_sync/03_delete_alma_not_in_aspace/remove_alma_items_01.py [resource_id]
python inventory_sync/02_create_update_aspace_not_in_alma/first_bound.py
python inventory_sync/04_holdings_events/holding_note.py [resource_id]
```

If `resource_id` is omitted, most scripts prompt for it. Confirmations that would normally ask `y/n` are auto-answered with `y` when run via the inventory sync processor.

## Related scripts (not on the main menu)

| Script | Role |
|--------|------|
| `02_create_update_aspace_not_in_alma/create_update_alma_items.py` | Alternate/older create-update path; menu tool 2 uses `bound_create_update.py` |
| `03_delete_alma_not_in_aspace/b_remove_alma_items_02.py` | Batch delete; **requires** `resource_id` as `sys.argv[1]`; skips interactive confirms |
| `04_holdings_events/aspace_events.py` | Manual menu to create MARC Created/Revised and EAD Published/Revised events |

## Directory layout

```
inventory_sync/
├── README.md
├── config.py
├── functions.py
├── 01_alma_items_ids_into_aspace/
│   └── ids_to_aspace.py
├── 02_create_update_aspace_not_in_alma/
│   ├── bound_create_update.py      # Tool 2
│   ├── first_bound.py              # Tool 5
│   └── create_update_alma_items.py # Alternate path
├── 03_delete_alma_not_in_aspace/
│   ├── remove_alma_items_01.py     # Tool 4 (report)
│   ├── remove_alma_items_02.py     # Tool 3 (delete)
│   └── b_remove_alma_items_02.py   # Batch delete
└── 04_holdings_events/
    ├── holding_note.py             # Tool 6
    ├── aspace_events.py
    └── event.json
```

## Runtime artifacts

Scripts may write under their own folders (often gitignored in day-to-day use):

- `error_log.csv` — per-tool errors  
- `summary_report.csv` — tool 4 report output  

Treat delete tools (**3** and batch `b_remove_alma_items_02.py`) carefully; prefer tool **4** (report) before deleting.
