# ArchivesSpace Resource Publisher

A Python application for reviewing and updating ArchivesSpace resource records to prepare them for publication. This tool provides an interactive interface for checking and updating various aspects of archival collection records.

## 🏗️ **Project Structure**

The application has been modularized for better maintainability and extensibility. Here's how it's organized:

```
scua_brief_aspace_publisher/
├── main.py                     # Main application entry point
├── core/                       # Core functionality
│   ├── __init__.py
│   ├── aspace_client.py       # ArchivesSpace API interactions
│   ├── event_creator.py       # Event record creation
│   └── external_publisher.py  # External publishing services
├── processors/                 # Data processing modules
│   ├── __init__.py
│   ├── title_processor.py     # Title field processing
│   ├── date_processor.py      # Date field processing
│   ├── instance_processor.py  # Instance and container processing
│   ├── agent_processor.py     # Agent record processing
│   ├── subject_processor.py   # Subject record processing
│   ├── extent_processor.py    # Extent information processing
│   ├── call_number_processor.py # Call number processing
│   ├── ead_processor.py       # EAD ID and location processing
│   ├── language_processor.py  # Language and script processing
│   ├── status_processor.py    # Finding aid status processing
│   ├── external_publishing_processor.py # External publishing workflow
│   └── inventory_sync_processor.py # Inventory synchronization
├── templates/                  # Template generation
│   ├── __init__.py
│   ├── note_templates.py      # Note creation templates
│   └── rights_templates.py    # Rights statement templates
├── utils/                      # Utility functions
│   ├── __init__.py
│   ├── formatters.py          # Data formatting utilities
│   ├── validators.py          # Data validation utilities
│   ├── publishing_helpers.py   # Publishing field update utilities
│   ├── logging_utils.py        # Logging utilities
│   └── ark_manager.py         # ARK identifier management
├── config/                     # Configuration files
│   └── __init__.py
├── login_materials/            # Authentication files
│   └── config.py.example.txt  # Example configuration
├── data/                       # Runtime data files
│   └── arks.csv                # ARK identifiers (copy from samples/arks.csv.example)
├── samples/                    # Sample data files
│   ├── complete_sample*.json   # Complete ArchivesSpace records
│   ├── sample_*.json           # Individual component samples
│   ├── arks.csv.example        # ARK identifiers template (copy to data/arks.csv)
│   └── subject_dictionary.csv  # Subject dictionary for selection
├── web/                        # Browser UI (experimental)
│   ├── app.py                  # Flask app entry point
│   ├── README.md               # Web interface docs
│   └── templates/
│       └── index.html          # Single-page UI
├── tests/                      # Test scripts and debugging tools
│   ├── test_*.py               # Test scripts for all functionality
│   └── debug_*.py              # Debug scripts for troubleshooting
├── docs/                       # Documentation
│   ├── ANNIF_INTEGRATION.md
│   ├── GETTING_STARTED_WITH_ANNIF.md
│   └── archive/                # Historical/internal docs (moved out of the way)
├── inventory_sync/             # Inventory synchronization tools
│   └── [various sync modules]
├── event.json                  # Event record template
├── requirements.txt            # Python dependencies
├── env.example                 # Environment variables example
└── .gitignore                  # Git ignore rules
```

## 🚀 **Getting Started**

### Prerequisites

- Python 3.7 or higher
- Access to ArchivesSpace API
- Required Python packages (see installation)

### Documentation

- **Annif integration overview**: `docs/ANNIF_INTEGRATION.md`
- **Annif setup step-by-step**: `docs/GETTING_STARTED_WITH_ANNIF.md`
- **Archived/internal project notes**: `docs/archive/`

### Installation

1. **Clone or download the project** to your local machine

2. **Set up your environment** (all authentication uses `.env`):
   ```bash
   # Copy the example environment file
   cp env.example .env
   
   # Edit .env with your credentials:
   #   AS_BASE_URL, AS_USERNAME, AS_PASSWORD  (ArchivesSpace)
   #   ALMA_BASE_URL, ALMA_API_KEY           (for inventory sync, if used)
   # No separate config file is required; the main app and inventory_sync both read from .env
   ```

3. **Set up ARK identifiers** (required for EAD location generation):
   ```bash
   # Create the data directory (if it doesn't exist)
   mkdir data
   
   # Copy the ARK template
   cp samples/arks.csv.example data/arks.csv
   
   # Edit data/arks.csv with your own ARK identifiers
   # Format: One ARK identifier per line (without the ark:/ prefix)
   # Example: 80444/xv340627
   ```

4. **Configure external publishing** (optional):
   ```bash
   # Edit .env to add external publishing URLs
   # These are required for Archives West and MARC publishing
   ```

5. **Install required packages** (if not already installed):
   ```bash
   pip install -r requirements.txt
   ```
   
   Or install manually:
   ```bash
   pip install requests python-dotenv
   ```

### Running the Application

```bash
python main.py
```

The application will:
1. Prompt you to log into ArchivesSpace
2. Ask for a resource ID to process
3. Offer an optional processor-selection menu (run all processors, or a comma-separated subset)
4. Guide you through reviewing and updating the selected aspects of the record

#### Running only specific processors

After the resource is loaded and collection info is displayed, you can choose:
- **`0` or Enter**: run the full tool (all processors)
- **Comma-separated numbers** (example: `1,4,5`): run only those processors, in normal order

### Web interface (experimental)

A local browser-based UI is available for users who prefer not to use the command line. It does not replace or change the CLI.

```bash
python web/app.py
```

Then open **http://127.0.0.1:5002** in your browser. You can log in, load a resource by ID, edit title/finding aid/filing title fields, and save. See `web/README.md` for details and optional `.env` settings (`FLASK_PORT`, `FLASK_SECRET_KEY`).

### Testing

The project includes test scripts for various functionality:

**Event Creation Testing:**
```bash
python tests/test_event_creation.py
```

**ARK Functionality Testing:**
```bash
python tests/test_ark_functionality.py
```

**Note Validation Testing:**
```bash
python tests/test_note_validation.py
```

**Note Summary Testing:**
```bash
python tests/test_note_summary.py
```

**Note Restart Testing:**
```bash
python tests/test_note_restart.py
```

**Subject Enhancement Testing:**
```bash
python tests/test_subject_enhancement.py
```

**Subject Interaction Testing:**
```bash
python tests/test_subject_interaction.py
```

**Acqinfo Note Testing:**
```bash
python tests/test_acqinfo_note.py
```

**Inventory Sync Integration Testing:**
```bash
python tests/test_inventory_sync_integration.py
```

**EAD Location Fix Testing:**
```bash
python tests/test_ead_location_fix.py
```

**Publishing Field Updates Testing:**
```bash
python tests/test_publishing_fields.py
```

**Inventory Sync Session Testing:**
```bash
python tests/test_inventory_sync_integration.py
```

These scripts allow you to test functionality independently of the main workflow.

## 📋 **What the Application Does**

This tool helps archivists prepare ArchivesSpace resource records for publication by providing interactive review and update capabilities for:

### **Core Record Information**
- **Title fields**: Main title, finding aid title, filing title with smart personal name formatting
- **Date fields**: Creation dates, bulk dates, date expressions
- **Call numbers**: Various identifier fields
- **EAD ID and location**: EAD file identifier and URL location with automatic ARK assignment and verification
- **Extent information**: Physical size and quantity descriptions

### **Notes Review**
- **Required notes**: Abstract, access restrictions, preferred citation, processing info, use restrictions, arrangement, immediate source of acquisition, biographical/historical
- **Template support**: Default templates for common note types
- **Content review**: Full content display without truncation
- **Special handling**: Always offers template overwrite for access and use restrictions
- **Note summary**: Comprehensive display of all notes with content preview at end of review
- **Review restart**: Option to restart the entire note review process after summary

### **Linked Records Review**
- **Subjects**: Review and manage subject headings with source and authority information
- **Subject Dictionary**: Display numbered list of available subjects from samples/subject_dictionary.csv
- **Subject Selection**: Add subjects by selecting numbers from the dictionary
- **Agents**: Review people, organizations, and families with publishing status
- **Instances**: Review physical container information and top container records

### **Technical Metadata**
- **Language and script**: Finding aid language, script, and language materials
- **Finding aid status**: Controlled vocabulary for description completeness
- **Rights statements**: Copyright and usage information

### **External Publishing**
- **Archives West Integration**: Publish to consortial repository
- **MARC Record Generation**: Create or update MARC records
- **Secure Configuration**: URLs stored in environment variables

### **Event Creation**
- **Automatic Event Tracking**: Creates ArchivesSpace event records after successful external publishing
- **Smart Event Detection**: Automatically determines if it's a new publication or revision
- **Event Types**: Archives West (EAD published/revised) and MARC (MARC published/revised) events
- **Audit Trail**: Complete tracking of external publishing activities

### **ARK Management**
- **Automatic ARK Assignment**: Retrieves ARK identifiers from data/arks.csv for EAD locations
- **Template Setup**: Users must copy samples/arks.csv.example to data/arks.csv and add their own ARKs
- **URL Generation**: Creates valid Archives West ARK URLs automatically
- **ARK Tracking**: Removes used ARKs from the CSV file to prevent duplicates
- **ARK Suggestions**: Automatically suggests ARK URLs when EAD location is blank
- **ARK Return**: Returns unused suggested ARKs back to the file
- **Fallback Options**: Allows custom EAD location URLs if ARKs are unavailable
- **Placeholder Detection**: Automatically detects and offers to fix placeholder EAD locations
- **Always Verify**: Always prompts for EAD location verification, even when EAD ID is correct

### **Note Validation**
- **Automatic Cleanup**: Validates and removes malformed notes before saving
- **Structure Validation**: Ensures notes have proper ArchivesSpace structure
- **Error Prevention**: Prevents save errors caused by invalid note formats
- **Content Verification**: Checks that notes have required content fields
- **Abstract Note Fixing**: Automatically fixes abstract notes to use proper singlepart structure

## 🔧 **How It Works**

### **Modular Architecture**

Each aspect of the record is handled by a specialized processor module:

- **`title_processor.py`**: Handles title field validation and updates with smart filing title suggestions for personal names
- **`date_processor.py`**: Manages date parsing, validation, and formatting
- **`instance_processor.py`**: Reviews container information, retrieves top container records, and allows editing of instance fields
- **`agent_processor.py`**: Manages agent records and offers publishing options
- **`subject_processor.py`**: Reviews subject headings and their metadata
- **`extent_processor.py`**: Handles physical extent information
- **`call_number_processor.py`**: Manages identifier fields
- **`ead_processor.py`**: Handles EAD ID and location fields with automatic ARK assignment from data/arks.csv. Always verifies EAD location and suggests ARKs when blank.
- **`language_processor.py`**: Sets language and script defaults
- **`status_processor.py`**: Manages finding aid status with controlled vocabulary
- **`external_publishing_processor.py`**: Handles Archives West and MARC record publishing

### **Template System**

The `templates/` directory contains functions for generating standardized content:

- **`note_templates.py`**: Creates notes with default templates and user customization
- **`rights_templates.py`**: Generates rights statements and manages copyright information

### **Utility Functions**

The `utils/` directory provides shared functionality:

- **`formatters.py`**: Formats data for display and handles note content extraction
- **`validators.py`**: Validates data formats and controlled vocabularies

### **API Integration**

The `core/aspace_client.py` module handles all ArchivesSpace API interactions:

- Authentication and session management
- Record retrieval and updates
- Error handling and response processing

The `core/external_publisher.py` module handles external publishing services:

- Archives West authentication and publishing
- MARC record generation and updates
- Secure session management for external services

The `core/event_creator.py` module handles event record creation:

- Automatic event creation after external publishing
- Smart detection of new vs. revised publications
- Event template management and customization

## 🎯 **Key Features**

### **Interactive Review Process**
- Step-by-step guidance through each record section
- Clear display of current values and available options
- Confirmation prompts for all changes
- Option to skip sections or keep current values
- Optional processor-selection menu (run a subset of processors)

### **Smart Defaults**
- Automatic detection of missing required fields
- Default templates for common note types
- Standardized language and script settings
- Controlled vocabulary for finding aid status
- Smart filing title suggestions for personal names (e.g., "John Smith papers" → "Smith (John) papers")

### **Error Handling**
- Graceful handling of API errors
- Fallback options when records can't be retrieved
- Clear error messages and recovery suggestions

### **Data Validation**
- Format validation for dates, years, and identifiers
- Controlled vocabulary enforcement
- Required field checking

### **External Publishing**
- Archives West integration for consortial repository publishing
- MARC record generation and updates
- Secure authentication for external services
- Automatic event creation for audit trail

### **Event Creation**
- Automatic ArchivesSpace event record creation
- Smart detection of publication vs. revision events
- Complete audit trail of external publishing activities
- Template-based event generation with customization

## 📝 **Usage Examples**

### **Processing a New Collection**
1. Run the application: `python main.py`
2. Enter your ArchivesSpace credentials when prompted
3. Enter the resource ID for the collection you want to process
4. (Optional) Select which processors to run (or run the full tool)
5. Follow the interactive prompts to review each section
5. Save changes and optionally publish the record

### **Adding Missing Notes**
- The application will automatically detect missing required notes
- Choose from default templates or enter custom content
- Review and edit existing notes as needed

### **Reviewing Linked Records**
- Subjects: Review each subject heading and its metadata
- Agents: Check publishing status and optionally publish unpublished agents
- Instances: Review container information and top container details

### **External Publishing**
- Archives West: Publish to consortial repository after ArchivesSpace publishing
- MARC Records: Generate or update MARC records for library catalogs
- Secure Authentication: Separate credentials for external services

### **Publishing Field Updates**
- **Finding Aid Author**: Automatically updates author field during publishing
  - Blank field: "Finding aid prepared by staff"
  - Existing field: Appends ", updated by staff" (unless already present)
- **Finding Aid Date**: Automatically updates date field during publishing
  - Blank field: Current year
  - Existing field: Appends "; current_year" if current year not present

### **Inventory Sync**
- Alma Integration: Synchronizes inventory between ArchivesSpace and Alma
- Tool 1: Add Alma IDs to ArchivesSpace top containers via barcode matching
- Tool 2: Update Alma item descriptions based on ArchivesSpace data
- Tool 3: Delete Alma items without linked ArchivesSpace containers
- Tool 4: Flag Alma items for deletion (report only)
- Tool 5: Create boundwith items and suppressed bib records
- Tool 6: Update holding notes based on ArchivesSpace publish status
- **Auto Resource ID**: Tools 1-4 and 6 automatically use the resource ID from the main application
- **Manual Entry**: Tool 5 (boundwith) requires manual top container ID entry
- **Smart Confirmation**: Deletion tools (3-4) still require additional confirmation for safety

### **Event Creation**
- Automatic: Events are created automatically after successful external publishing
- Manual Testing: Use `test_event_creation.py` to test event creation independently
- Audit Trail: All external publishing activities are tracked in ArchivesSpace events

### **ARK Management**
- Setup Required: Copy `samples/arks.csv.example` to `data/arks.csv` and add your own ARK identifiers
- Automatic Assignment: ARKs are automatically assigned from data/arks.csv when creating EAD locations
- URL Generation: Creates valid Archives West URLs like `http://archiveswest.orbiscascade.org/findaid/ark:/80444/xv340627`
- ARK Suggestions: When EAD location is blank, the script automatically suggests the next available ARK
- ARK Return: If a suggested ARK is declined, it's returned to the file for future use
- Always Verify: EAD location is always verified, even when EAD ID is confirmed as correct
- Testing: Use `test_ark_functionality.py` to test ARK retrieval and URL creation
- Management: Used ARKs are automatically removed from data/arks.csv to prevent duplicates

## 🔮 **Future Enhancements**

The modular structure makes it easy to add new features:

- **Archives West Integration**: Export records to Archives West
- **MARC Record Generation**: Create MARC records for library catalogs
- **Event Creation**: Automatic ArchivesSpace event records for audit trail
- **Batch Processing**: Process multiple records at once
- **Enhanced Validation**: More sophisticated data validation rules
- **UI Improvements**: Web interface or enhanced command-line interface
- **Reporting**: Generate reports on processing activities

## 🛠️ **Development**

### **Adding New Processors**
1. Create a new file in the `processors/` directory
2. Implement the required functions
3. Add imports to `main.py`
4. Update the main workflow to call your new processor

### **Adding New Templates**
1. Create functions in the appropriate `templates/` file
2. Follow the existing pattern for template generation
3. Update the main workflow to use your new templates

### **Adding New Utilities**
1. Add functions to the appropriate `utils/` file
2. Import and use them in your processors or templates

### **Adding New Core Modules**
1. Create a new file in the `core/` directory
2. Implement the required classes and functions
3. Add imports to `main.py` and other modules as needed
4. Follow the existing pattern for API interactions and error handling

## 📞 **Support**

For questions or issues:
1. Check the error messages for guidance
2. Review the sample JSON files to understand data structures
3. Examine the processor modules for implementation examples

## 📄 **License**

This project is developed for the Special Collections and University Archives at the University of Oregon Libraries. The source code is released under the **MIT License**; see the [`LICENSE`](LICENSE) file.

---

**Note**: This application is designed for use with ArchivesSpace and requires appropriate API access and permissions.
