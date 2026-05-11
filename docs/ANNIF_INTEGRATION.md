# Annif MLLM Subject and Agent Analysis Integration

This document explains how to use the Institution-specific Annif MLLM integration for subject and agent analysis.

## Overview

The subject and agent processors now support two modes:
1. **Dictionary/Standard mode** (default): Uses a CSV dictionary of predefined subjects/agents
2. **Annif mode**: Uses the Institution-specific Annif toolkit running in Docker to analyze records and suggest subjects/agents

## Prerequisites

1. **Docker Desktop** must be installed and running
2. **Local Annif toolkit** must be set up at `path\to\your\annif-toolkit`
3. **Annif container** must be started
4. **Annif web service** must be running

## Setting Up Annif

### ⭐ Recommended Method: Docker Compose

The Local Annif toolkit uses Docker Compose as the preferred, stable method:

```powershell
# Navigate to the Local Annif toolkit directory
cd path\to\your\annif-toolkit

# Start Annif (web UI starts automatically)
docker-compose up -d

# View logs
docker-compose logs -f annif
```

The service will be available at: **http://localhost:5000/**

### Alternative: Docker Run Method

If you prefer using `docker run` directly:

```powershell
# Navigate to the Local Annif toolkit directory
cd path\to\your\annif-toolkit

# Start the container
docker run -v path\to\your\annif-toolkit:/app -p 5000:5000 -p 8888:8888 --name local_annif -it --rm -u root quay.io/natlibfi/annif:1.4
```

Then in a new PowerShell window, start the web service:
```powershell
docker exec -d local_annif bash -c "cd /app && annif run --host 0.0.0.0"
```

If the container name already exists:
```powershell
docker rm -f local_annif
# Then run the docker run command again
```

### 3. Verify the Setup

You can verify the service is running by visiting:
- Web UI: http://localhost:5000/
- API Info: http://localhost:5000/v1/
- Swagger UI: http://localhost:5000/v1/ui/

## Using Annif Mode

### Enable Annif Mode

Set the environment variable in your `.env` file:

```env
SUBJECT_PROCESSOR_MODE=annif
AGENT_PROCESSOR_MODE=annif
```

Or leave it unset/default to use dictionary/standard mode:

```env
SUBJECT_PROCESSOR_MODE=dictionary
AGENT_PROCESSOR_MODE=standard
```

### Choose Annif Project/Algorithm

You can configure which Annif project (algorithm) to use for analysis. The Local Annif toolkit provides several options:

#### Subject Analysis Modes

**Unified Mode (default):**
Uses a single project for all subject types. Set in your `.env` file:

```env
ANNIF_SUBJECT_MODE=unified
ANNIF_SUBJECT_PROJECT=scua-subjects-mllm
```

Available unified projects:
- `scua-subjects-mllm` (default) - MLLM algorithm
- `scua-subjects-tfidf` - TFIDF algorithm
- `scua-subjects-omikuji` - Omikuji algorithm
- `scua-subjects-ensemble` - Ensemble (combines all three algorithms - typically best results)

**Split Mode:**
Uses separate projects for genre/form terms and topical subjects. Set in your `.env` file:

```env
ANNIF_SUBJECT_MODE=split
ANNIF_GENRE_FORM_SUBJECT_PROJECT=scua-genre-form-subjects-mllm
ANNIF_TOPICAL_SUBJECT_PROJECT=scua-topical-subjects-mllm
```

Available genre/form projects:
- `scua-genre-form-subjects-mllm` (default) - MLLM algorithm
- `scua-genre-form-subjects-tfidf` - TFIDF algorithm
- `scua-genre-form-subjects-omikuji` - Omikuji algorithm
- `scua-genre-form-subjects-ensemble` - Ensemble

Available topical projects:
- `scua-topical-subjects-mllm` (default) - MLLM algorithm
- `scua-topical-subjects-tfidf` - TFIDF algorithm
- `scua-topical-subjects-omikuji` - Omikuji algorithm
- `scua-topical-subjects-ensemble` - Ensemble

In split mode, suggestions are displayed as two separate sets:
1. **Genre/Form Subject Suggestions** - displayed first
2. **Topical Subject Suggestions** - displayed second

You can select from each set independently.

#### Agent Analysis

**For Agent Analysis:**
- `scua-agents-mllm` (default) - MLLM algorithm
- `scua-agents-tfidf` - TFIDF algorithm
- `scua-agents-omikuji` - Omikuji algorithm
- `scua-agents-ensemble` - Ensemble (combines all three algorithms - typically best results)

Set in your `.env` file:

```env
# Use ensemble projects (recommended for best results)
ANNIF_SUBJECT_MODE=unified
ANNIF_SUBJECT_PROJECT=scua-subjects-ensemble
ANNIF_AGENT_PROJECT=scua-agents-ensemble

# Or use split mode for subjects
# ANNIF_SUBJECT_MODE=split
# ANNIF_GENRE_FORM_SUBJECT_PROJECT=scua-genre-form-subjects-ensemble
# ANNIF_TOPICAL_SUBJECT_PROJECT=scua-topical-subjects-ensemble
```

If not set, defaults to unified mode with `scua-subjects-mllm` and `scua-agents-mllm`.

### Running the Tool

1. Ensure Docker is running and Annif service is started (see above)
2. Run the main application: `python main.py`
3. When you reach the subjects/agents review step, the tool will:
   - Check if Annif is available
   - If available, offer to analyze the record with Annif
   - Display subject/agent suggestions with confidence scores
   - Allow you to select which suggestions to add
   - Still offer dictionary/standard mode as a fallback

### Workflow

1. **Review existing subjects** (if any)
2. **Get Annif suggestions**: The tool extracts text from:
   - Title
   - Finding aid title
   - Notes (first 5 notes, truncated to 1000 chars each)
3. **Review suggestions**: See up to 15 suggestions with confidence scores
4. **Select subjects**: Choose which suggestions to add (e.g., "1,3,5")
5. **Optional dictionary fallback**: Still available if needed

## Troubleshooting

### Annif Service Not Available

If you see "Annif service is not available":
1. Check Docker Desktop is running
2. Verify container is started: `docker ps` (should see "annif" container)
3. Check service is running: Visit http://localhost:5000/v1/ in browser
4. If service isn't running, start it (see step 2 above)

### No Suggestions Returned

If Annif returns no suggestions:
- The tool will automatically fall back to dictionary/standard mode
- Check that the SCUA MLLM projects (`scua-subjects-mllm` and `scua-agents-mllm`) are properly configured in `projects.cfg`
- Verify the projects have been trained (see the Local Annif toolkit documentation)

### Connection Errors

If you get connection errors:
- Ensure the container is running: `docker ps`
- Check port 5000 isn't blocked by firewall
- Try accessing http://localhost:5000/v1/ directly in a browser

## Technical Details

### API Endpoint

The integration uses the Annif REST API:
- **Subject Endpoint**: `POST http://localhost:5000/v1/projects/scua-subjects-mllm/suggest`
- **Agent Endpoint**: `POST http://localhost:5000/v1/projects/scua-agents-mllm/suggest`
- **Projects**: `scua-subjects-mllm` (for subjects) and `scua-agents-mllm` (for agents)
- **Default limit**: 10 suggestions (configurable)

### Response Format

Annif returns suggestions in this format:
```json
{
  "results": [
    {
      "uri": "http://example.org/subject/123",
      "label": "Subject Name",
      "score": 0.95
    }
  ]
}
```

### Files Modified

- `processors/subject_processor.py`: Main integration logic for subjects
- `processors/agent_processor.py`: Main integration logic for agents
- `processors/annif_client.py`: Annif REST API client
- `env.example`: Configuration options

## Notes

- The Institution-specific Annif toolkit is located at `path\to\your\annif-toolkit`
- Dictionary/standard mode remains the default and is fully functional
- Annif mode gracefully falls back to dictionary/standard mode if Annif is unavailable
- Both modes can be used together (Annif suggestions + dictionary selection)
- For detailed setup instructions, see `path\to\your\annif-toolkit\DOCKER_SETUP.md` and `path\to\your\annif-toolkit\README.md`

