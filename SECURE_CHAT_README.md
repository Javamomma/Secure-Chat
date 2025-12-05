# My Organization Secure Chat System

## Overview
This project implements a **Confidential Chat System** for My Organization (My Organization), designed to provide a secure, private, and independent AI environment. It leverages **LibreChat** as the UI/Orchestrator and **SearXNG** for private, anonymized web search.

**Key Features:**
*   **Confidentiality**: No data retention (ZDR) via OpenRouter.
*   **Private Search**: Local SearXNG instance proxies searches, hiding the user's IP and query history from search engines (Google/Bing).
*   **Independence**: Runs locally via Docker, decoupled from any single corporate AI provider's ecosystem.

## Architecture
*   **UI**: LibreChat (running on `localhost:3080`)
*   **Search**: SearXNG (running on `localhost:8080`)
*   **LLM Gateway**: OpenRouter (configured for Zero Data Retention models)
*   **Orchestration**: `cli` CLI (manages the Docker stack)

## Quick Start

### 1. Prerequisites
*   Docker Desktop (Must be running)
*   `cli` CLI installed and configured
*   OpenRouter API Key (in `.env`)

### 2. Commands
The system is managed via the `cli` CLI skill `secure-chat`.

*   **Start**: `secure-chat start`
*   **Stop**: `secure-chat stop`
*   **Status**: `secure-chat status`
*   **Audit Logs**: `secure-chat audit` (Checks for plaintext leaks)

### 3. Access
*   **Chat**: [http://localhost:3080](http://localhost:3080)
*   **Search Console**: [http://localhost:8080](http://localhost:8080)

---

## Installation & Configuration Log

### 1. Repository Setup
*   Cloned `LibreChat` to `~/projects/LibreChat`.
*   Created `docker-compose.override.yml` to add `searxng` service and custom volume mounts.

### 2. Security Configuration
*   **Env Variables**: Generated secure random hex keys for `CREDS_KEY`, `CREDS_IV`, `JWT_SECRET`, etc.
*   **SearXNG**: Generated a secure `secret_key` in `searxng/settings.yml` to prevent startup failures.
*   **Registration**: Enabled `ALLOW_REGISTRATION=true` to allow the initial admin account creation.

### 3. Integration
*   **LibreChat Config**: Created `librechat.yaml` (v1.1.4) to define `OpenRouter` as a custom endpoint and enable the `searxng` plugin.
*   **My Organization Skill**: Created `~/.pai/skills/secure-chat/skill.py` to wrap Docker Compose commands into the `cli` CLI.

---

## Troubleshooting History (Issues & Resolutions)

During the initial setup (Dec 2025), we encountered and resolved the following critical issues. **Refer to this list if you need to rebuild or debug the system in the future.**

### 1. Docker Input/Output Error (Critical)
*   **Symptoms**: `failed to perform sync: input/output error`, Docker daemon crashing, containers failing to pull.
*   **Cause**: **Disk Full**. The host machine had <150MB of free space, causing Docker to fail catastrophically during image pulls.
*   **Resolution**:
    1.  Cleared ~10GB of disk space.
    2.  Forcibly killed hung Docker processes (`kill -9`).
    3.  Restarted Docker Desktop.

### 2. Connection Refused (localhost:3080)
*   **Symptoms**: `secure-chat start` reported success, but the browser showed "Connection Refused". `docker ps` showed containers restarting or not listening.
*   **Cause**: Docker Desktop was in a "zombie" state after the disk space crash.
*   **Resolution**: Full restart of the Docker Desktop application.

### 3. Permission Denied (Logs)
*   **Symptoms**: LibreChat container crashing loop. Logs showed: `EACCES: permission denied, open '/app/api/logs/error-...'`.
*   **Cause**: The Node.js process inside the container (running as a non-root user) did not have write permissions to the host-mounted `logs` directory.
*   **Resolution**:
    1.  Updated `docker-compose.override.yml` to mount `./logs:/app/api/logs` (correct path for this image).
    2.  Ran `chmod -R 777 ./logs` on the host to ensure the container could write to it.

### 4. SearXNG Startup Failure
*   **Symptoms**: SearXNG container restarting. Logs showed: `server.secret_key is not changed`.
*   **Cause**: SearXNG security policy requires a unique secret key; the default "ultrasecretkey" triggers a fatal error.
*   **Resolution**: Generated a random 32-byte hex key and injected it into `searxng/settings.yml`.

### 5. Invalid LibreChat Configuration
*   **Symptoms**: LibreChat crashing with `ZodError` / `Unrecognized key(s) in object: 'openRouter'`.
*   **Cause**: The `librechat.yaml` was using an outdated schema structure.
*   **Resolution**: Rewrote `librechat.yaml` to use the modern v1.1.4 schema, defining OpenRouter under `endpoints.custom`.

### 6. RAG/Embeddings Crash
*   **Symptoms**: `ModuleNotFoundError: No module named 'langchain_huggingface'`.
*   **Cause**: The `librechat-rag-api-dev-lite` image was missing dependencies for the configured local HuggingFace embeddings.
*   **Resolution**: Removed local embedding configuration from `.env` to allow the system to start without the heavy RAG service (Chat and Search remain functional).

---

## Files & Structure

*   `~/projects/LibreChat/`
    *   `.env`: Secrets and API keys (Gitignored).
    *   `librechat.yaml`: Model and Plugin configuration.
    *   `docker-compose.override.yml`: My Organization-specific Docker overrides (SearXNG, mounts).
    *   `searxng/settings.yml`: Search engine configuration.
    *   `My Organization_SECURE_CHAT_README.md`: This file.

*   `~/projects/cli-workflow/.pai/skills/secure-chat/`
    *   `skill.py`: The Python script powering `secure-chat`.
    *   `context.md`: AI context for the skill.
