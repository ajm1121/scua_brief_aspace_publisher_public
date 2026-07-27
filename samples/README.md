# Samples Directory

Sample and template files for configuration, Annif/event shapes, and subject selection.

## Files

### Configuration / reference

| File | Purpose |
|------|---------|
| **`arks.csv.example`** | Template for ARK identifiers — copy to `data/arks.csv` and add your ARKs (one per line, without the `ark:/` prefix) |
| **`subject_dictionary.csv`** | Numbered subject list used by subjects review in **dictionary** mode |

### Event samples

| File | Purpose |
|------|---------|
| **`ai_subj_event_sample.json`** | Example ArchivesSpace event shape for AI subjects/agents attribution |
| **`scripted_revision_event_sample.json`** | Example scripted revision event shape |

## Usage

- **ARKs**: `cp samples/arks.csv.example data/arks.csv`, then edit `data/arks.csv`
- **Subjects**: loaded by `processors/subject_processor.py` when `SUBJECT_PROCESSOR_MODE` is unset or `dictionary`
- **Event samples**: reference for `core/event_creator.py` and related tests — not loaded automatically at runtime

## Notes

- Do not put production credentials or institution-specific secrets in this folder
- Prefer validating JSON against a live ArchivesSpace response before relying on sample shapes in new code
