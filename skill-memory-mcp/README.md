# Skill Memory MCP Server

A universal self-improving skill memory layer for AI coding agents.

This project creates persistent procedural memory for agents like Roo Code, Cursor, and Claude Code. The system acts as a shared library where multiple agents and team members can retrieve, utilize, and improve coding skills over time based on actual usage and reflection.

## Architecture

- **Backend:** Python 3.12+, FastMCP, FastAPI, SQLAlchemy, SQLite, ChromaDB, Sentence-Transformers.
- **Frontend:** React, Tailwind CSS, Vite.
- **Storage:** Markdown files represent the source of truth for skills, while the database and vector store handle metadata, metrics, and semantic search.

## Features

- **Search Skills:** Semantically search for skills relevant to the current task.
- **Create & Update Skills:** Manage procedural knowledge via human-readable Markdown with version history.
- **Session Reflection:** Analyze completed work to extract reusable knowledge and decide whether to create or update a skill.
- **Metrics Tracking & Auto-Deactivation:** Track skill success rates. Skills with high failure rates are automatically deactivated to prevent propagating bad habits.
- **Web UI:** A clean dashboard to visualize and manage the skill library.

## Getting Started

### 1. Installation

Clone the repository and install the backend dependencies:

```bash
cd skill-memory-mcp
pip install -r requirements.txt
```

Install frontend dependencies:

```bash
cd frontend
npm install
```

### 2. Running the System

Start the backend API for the UI:

```bash
cd backend
uvicorn app.api:app --reload
```

Start the React Frontend:

```bash
cd frontend
npm run dev
```

### 3. Connecting Agents

#### Roo Code Configuration

Add the following to your MCP configuration to connect Roo Code to the skill memory layer.

```json
{
  "mcpServers": {
    "skill-memory-mcp": {
      "command": "python",
      "args": ["/path/to/skill-memory-mcp/backend/app/server.py"]
    }
  }
}
```

### 4. Creating Skills Manually

Skills are stored as Markdown files in the `skills/` directory. You can create them manually by following the format:

```md
# Skill Name

## Description
...

## When to use
...

## Requirements
...

## Procedure
...

## Examples
...

## Common mistakes / Pitfalls
...
```

The system will index these skills into the vector database upon startup/sync. Examples can be found in `skills/examples/`.
