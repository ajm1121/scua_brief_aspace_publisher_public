# Tests Directory

This directory contains all test scripts and debugging tools for the ArchivesSpace Resource Publisher.

## Test Scripts

### Core Functionality Tests
- **`test_acqinfo_note.py`** - Tests the Immediate Source of Acquisition note functionality
- **`test_ark_functionality.py`** - Tests ARK retrieval and URL generation
- **`test_ead_id_order.py`** - Tests EAD ID review order in the workflow
- **`test_ead_location_fix.py`** - Tests EAD location placeholder fixes
- **`test_event_creation.py`** - Tests ArchivesSpace event creation
- **`test_instance_editing.py`** - Tests instance editing functionality
- **`test_inventory_sync_integration.py`** - Tests inventory sync integration
- **`test_no_subjects.py`** - Tests subject processing with no existing subjects
- **`test_note_processing.py`** - Tests note processing workflow
- **`test_note_restart.py`** - Tests note review restart functionality
- **`test_note_summary.py`** - Tests comprehensive note summary display
- **`test_note_validation.py`** - Tests note validation and cleanup
- **`test_subject_enhancement.py`** - Tests subject dictionary functionality
- **`test_subject_interaction.py`** - Tests subject interaction workflow

### Debug Scripts
- **`debug_bioghist.py`** - Debug script for bioghist note issues
- **`debug_note_processing.py`** - Debug script for note processing
- **`debug_subject_processor.py`** - Debug script for subject processor

## Running Tests

To run a specific test:
```bash
python tests/test_script_name.py
```

To run all tests (if you create a test runner):
```bash
python -m pytest tests/
```

## Test Data

Most tests use sample data from the `samples/` directory. Make sure the sample files are available when running tests.

## Notes

- Tests are designed to be run independently
- Some tests may require ArchivesSpace connection
- Debug scripts are for troubleshooting specific issues
- All tests include error handling and user-friendly output
