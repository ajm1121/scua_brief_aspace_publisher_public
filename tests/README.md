# Tests Directory

Standalone test and debug scripts for the ArchivesSpace Resource Publisher. These are meant to be run individually (there is no formal pytest suite configured in this tree).

## Test scripts

### Core / workflow

| Script | Focus |
|--------|--------|
| `test_acqinfo_note.py` | Immediate Source of Acquisition note |
| `test_ark_functionality.py` | ARK retrieval and URL generation |
| `test_ead_id_order.py` | EAD ID review order in the workflow |
| `test_ead_location_fix.py` | EAD location placeholder fixes |
| `test_event_creation.py` | ArchivesSpace event creation |
| `test_instance_editing.py` | Instance / top container editing |
| `test_inventory_sync_integration.py` | Inventory sync wiring and session handling |
| `test_publishing_fields.py` | Finding aid author/date updates on publish |

### Notes

| Script | Focus |
|--------|--------|
| `test_note_processing.py` | Note processing workflow |
| `test_note_restart.py` | Note review restart |
| `test_note_summary.py` | Note summary display |
| `test_note_validation.py` | Note validation and cleanup |

### Subjects

| Script | Focus |
|--------|--------|
| `test_no_subjects.py` | Subject processing with no existing subjects |
| `test_subject_enhancement.py` | Subject dictionary behavior |
| `test_subject_interaction.py` | Subject interaction workflow |

## Debug scripts

| Script | Focus |
|--------|--------|
| `debug_bioghist.py` | Bioghist note issues |
| `debug_note_processing.py` | Note processing |
| `debug_subject_processor.py` | Subject processor |

## Running tests

From the project root:

```bash
python tests/test_ark_functionality.py
python tests/test_event_creation.py
python tests/test_publishing_fields.py
```

Optional (only if you install pytest yourself):

```bash
python -m pytest tests/
```

## Requirements

- Many scripts expect `samples/` files (e.g. ARK example, subject dictionary, event samples)
- Some need a live ArchivesSpace connection and a valid `.env` / session
- Inventory sync tests also need Alma config when exercising those paths

## Notes

- Tests are independent — run what you need while preparing a demo or debugging
- Debug scripts are for troubleshooting, not automated CI
