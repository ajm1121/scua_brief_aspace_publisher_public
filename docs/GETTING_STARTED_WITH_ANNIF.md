# Getting Started with Annif Integration - Step by Step Guide

This guide will walk you through setting up and running the Institution-specific Annif subject and agent analysis integration, even if you're new to Docker.

## What You Need

- Docker Desktop installed on your Windows computer
- The Local Annif toolkit (already at `path\to\your\annif-toolkit`)
- This tool configured to use annif mode

---

## Step 1: Install Docker Desktop (if not already installed)

1. Download Docker Desktop for Windows from: https://www.docker.com/products/docker-desktop/
2. Install it following the installation wizard
3. **Important:** When prompted, make sure to enable "File Sharing" for your C: drive
   - Go to Docker Desktop → Settings → Resources → File Sharing
   - Make sure `C:` is checked/enabled
4. Start Docker Desktop (you should see a whale icon in your system tray when it's running)

---

## Step 2: Verify Docker is Running

1. Open PowerShell (you can search for "PowerShell" in the Start menu)
2. Type this command and press Enter:
   ```powershell
   docker --version
   ```
3. You should see something like `Docker version 20.10.x` - this means Docker is working!

---

## Step 3: Start the Annif Docker Container

### ⭐ Recommended Method: Docker Compose

The Local Annif toolkit uses Docker Compose, which is the easiest and most stable method:

1. Open PowerShell
2. Navigate to the Local Annif toolkit directory:
   ```powershell
   cd path\to\your\annif-toolkit
   ```
3. Start Annif using Docker Compose:
   ```powershell
   docker-compose up -d
   ```

   **What this command does:**
   - Builds the custom Docker image (if needed)
   - Starts the container named "local_annif"
   - Automatically starts the Annif web service
   - Makes the service accessible on port 5000
   - Mounts all necessary volumes

   **Benefits of Docker Compose:**
   - ✅ Automatic web service startup
   - ✅ Easier to manage (start/stop/restart)
   - ✅ More stable and production-ready
   - ✅ Configuration in one file

   **If you get an error about the container name already existing:**
   ```powershell
   docker-compose down
   ```
   Then run `docker-compose up -d` again.

### Alternative: Docker Run Method

If you prefer using `docker run` directly:

1. Open PowerShell
2. Navigate to the Local Annif toolkit directory:
   ```powershell
   cd path\to\your\annif-toolkit
   ```
3. Run this command:
   ```powershell
   docker run -v path\to\your\annif-toolkit:/app -p 5000:5000 -p 8888:8888 --name local_annif -it --rm -u root quay.io/natlibfi/annif:1.4
   ```

   **What this command does:**
   - `-v path\to\your\annif-toolkit:/app` - Connects your local Local Annif toolkit to the container
   - `-p 5000:5000` - Makes the Annif web service accessible on port 5000
   - `--name local_annif` - Names the container "local_annif"
   - `-it` - Makes it interactive (you'll see output)
   - `--rm` - Automatically removes the container when you stop it
   - `quay.io/natlibfi/annif:1.4` - The Annif Docker image to use

   **If you get an error about the container name already existing:**
   ```powershell
   docker rm -f local_annif
   ```
   Then run the `docker run` command again.

---

## Step 4: Start the Annif Web Service

### If Using Docker Compose (Recommended)

**Good news!** If you used `docker-compose up -d`, the web service starts automatically. You can skip to Step 5.

To verify it's running:
```powershell
docker-compose logs -f annif
```

You should see output indicating the service is running on port 5000.

### If Using Docker Run

You need to start the web service manually:

1. Open a **NEW** PowerShell window (keep the container window open if you used `-it`)
2. Run this command:
   ```powershell
   docker exec -d local_annif bash -c "cd /app && annif run --host 0.0.0.0"
   ```
3. The `-d` flag runs it in the background, so you won't see output, but it's running

**Alternative:** If you're inside the container (you see `root@...:/app#`), type:
```bash
annif run --host 0.0.0.0
```

You'll see output like:
```
 * Running on http://0.0.0.0:5000
```

**Keep this window open!** The service is now running.

---

## Step 5: Verify Annif is Running

1. Open your web browser
2. Go to: http://localhost:5000/v1/
3. You should see a JSON response like:
   ```json
   {
     "title": "Annif REST API",
     "version": "1.0.0"
   }
   ```

   **If you see this, Annif is working!** ✅

   **If you get "connection reset" or can't connect:**
   - Make sure the container is still running (check the window where you started it)
   - Make sure you completed Step 4 (starting the web service)
   - Try Step 4 again

---

## Step 6: Configure Your Tool to Use Annif Mode

1. Open your `.env` file in the `scua_brief_aspace_publisher` directory
2. Add or update these lines to enable annif mode:
   ```
   SUBJECT_PROCESSOR_MODE=annif
   AGENT_PROCESSOR_MODE=annif
   ```
   Or enable just one:
   ```
   SUBJECT_PROCESSOR_MODE=annif
   # AGENT_PROCESSOR_MODE=standard  # Leave as standard or omit
   ```

3. **(Optional)** Choose which Annif project/algorithm to use:
   ```
   # Use ensemble projects (recommended - combines multiple algorithms for best results)
   ANNIF_SUBJECT_PROJECT=scua-subjects-ensemble
   ANNIF_AGENT_PROJECT=scua-agents-ensemble
   
   # Or use individual algorithms:
   # ANNIF_SUBJECT_PROJECT=scua-subjects-mllm  (default)
   # ANNIF_SUBJECT_PROJECT=scua-subjects-tfidf
   # ANNIF_SUBJECT_PROJECT=scua-subjects-omikuji
   # ANNIF_AGENT_PROJECT=scua-agents-mllm  (default)
   # ANNIF_AGENT_PROJECT=scua-agents-tfidf
   # ANNIF_AGENT_PROJECT=scua-agents-omikuji
   ```
   If not specified, defaults to `scua-subjects-mllm` and `scua-agents-mllm`.

   For the complete list of project IDs (including notes-trained backends and `*-ensemble-notes` projects added in local_annif), see **`env.example`** in this repository. You can confirm what is running with `curl http://localhost:5000/v1/projects`.

4. Save the file

---

## Step 7: Run Your Tool

1. Make sure:
   - ✅ Docker Desktop is running (whale icon in system tray)
   - ✅ The Annif container is running (check with `docker ps` or `docker-compose ps`)
   - ✅ The Annif web service is started (if using docker run, you completed Step 4; docker-compose starts it automatically)
   - ✅ You can access http://localhost:5000/v1/ in your browser
   - ✅ Your `.env` file has `SUBJECT_PROCESSOR_MODE=annif` (and optionally `AGENT_PROCESSOR_MODE=annif`)

2. Run your tool:
   ```powershell
   python main.py
   ```

3. When you reach the subjects/agents review step, you should see:
   - "SUBJECTS REVIEW (Annif Mode)" or "AGENTS REVIEW (Annif Mode)"
   - An option to get subject/agent suggestions from Annif

---

## Troubleshooting

### "Annif service is not available" error

**Check 1:** Is Docker Desktop running?
- Look for the whale icon in your system tray (bottom right)
- If not there, start Docker Desktop

**Check 2:** Is the container running?
```powershell
docker ps
```
Or if using docker-compose:
```powershell
docker-compose ps
```
You should see a container named "local_annif". If not, go back to Step 3.

**Check 3:** Is the web service started?
- Try visiting http://localhost:5000/v1/ in your browser
- If it doesn't work, go back to Step 4 and start the service

**Check 4:** Restart the web service

If using docker-compose:
```powershell
docker-compose restart annif
```

If using docker run:
```powershell
docker exec -d local_annif bash -c "cd /app && annif run --host 0.0.0.0"
```

### Container won't start

**Error: "container name already exists"**

If using docker-compose:
```powershell
docker-compose down
```
Then try Step 3 again.

If using docker run:
```powershell
docker rm -f local_annif
```
Then try Step 3 again.

**Error: "port 5000 is already in use"**
- Something else is using port 5000
- You can stop the existing container: `docker stop annif`
- Or find what's using port 5000 and stop it

### Can't access http://localhost:5000

1. Make sure the container is running: `docker ps`
2. Make sure the web service is started (Step 4)
3. Try waiting a few seconds - it might still be starting up
4. Check Windows Firewall isn't blocking it

---

## Starting Annif in the Future

Once you've done the setup once, here's the quick process for future use:

### Using Docker Compose (Recommended)

1. **Start Docker Desktop** (if not already running)

2. **Start Annif** (in PowerShell):
   ```powershell
   cd path\to\your\annif-toolkit
   docker-compose up -d
   ```

3. **Verify it's working:** Visit http://localhost:5000/v1/ in your browser

4. **Run your tool** - it will now use Annif for subject and agent analysis!

### Using Docker Run

1. **Start Docker Desktop** (if not already running)

2. **Start the container** (in PowerShell):
   ```powershell
   cd path\to\your\annif-toolkit
   docker run -v path\to\your\annif-toolkit:/app -p 5000:5000 -p 8888:8888 --name local_annif -it --rm -u root quay.io/natlibfi/annif:1.4
   ```

3. **In a NEW PowerShell window, start the web service:**
   ```powershell
   docker exec -d local_annif bash -c "cd /app && annif run --host 0.0.0.0"
   ```

4. **Verify it's working:** Visit http://localhost:5000/v1/ in your browser

5. **Run your tool** - it will now use Annif for subject and agent analysis!

---

## Stopping Annif

When you're done:

### If Using Docker Compose

```powershell
cd path\to\your\annif-toolkit
docker-compose down
```

### If Using Docker Run

1. **Stop the web service** (if running in foreground, press `Ctrl+C` in that window)

2. **Stop the container:**
   ```powershell
   docker stop local_annif
   ```

   Or just close the container window (since we used `--rm`, it will automatically clean up)

---

## Quick Reference Commands

| What you want to do | Command (Docker Compose) | Command (Docker Run) |
|---------------------|-------------------------|---------------------|
| Check if container is running | `docker-compose ps` | `docker ps` |
| Start Annif | `docker-compose up -d` | `docker run ...` (see Step 3) |
| Start the web service | (automatic) | `docker exec -d local_annif bash -c "cd /app && annif run --host 0.0.0.0"` |
| Stop the container | `docker-compose down` | `docker stop local_annif` |
| Remove the container | `docker-compose down` | `docker rm -f local_annif` |
| Check if Annif is responding | Visit http://localhost:5000/v1/ in browser | Visit http://localhost:5000/v1/ in browser |
| See container logs | `docker-compose logs -f annif` | `docker logs local_annif` |

---

## Need Help?

If you're still having issues:

1. Make sure you followed each step in order
2. Check the troubleshooting section above
3. Verify Docker Desktop is running (whale icon in system tray)
4. Try the "Quick Reference Commands" to check the status of everything

**Note:** If using Docker Compose, the container runs in the background, so you don't need to keep a window open. If using `docker run` with `-it`, you'll need to keep the container window open.

