# Samples Directory

This directory contains sample data files used for testing and development of the ArchivesSpace Resource Publisher.

## Sample Files

### Complete ArchivesSpace Records
- **`complete_sample.json`** - Complete ArchivesSpace resource record (original)
- **`complete_sample2.json`** - Complete ArchivesSpace resource record with subjects
- **`complete_sample3.json`** - Complete ArchivesSpace resource record with acqinfo note
- **`unprocessed_sample.json`** - Unprocessed ArchivesSpace resource record

### Individual Component Samples
- **`sample_agent.json`** - Sample agent record
- **`sample_subject.json`** - Sample subject record
- **`sample_top_container.json`** - Sample top container record

### Configuration Samples
- **`arks.csv.example`** - Example template for ARK identifiers (copy to `data/arks.csv`)
- **`subject_dictionary.csv`** - Sample subject dictionary for subject selection

## Usage

These files are used by:
- Test scripts in the `tests/` directory
- Development and debugging
- Documentation examples
- Integration testing

## File Formats

- **JSON files**: ArchivesSpace API response format
- **CSV files**: Configuration and reference data

## Notes

- These are sample files and should not contain real production data
- Files may be updated as the application evolves
- Use these files as templates for your own data structures
- Always validate data structure before using in production
