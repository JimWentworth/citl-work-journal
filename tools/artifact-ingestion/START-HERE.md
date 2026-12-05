# Start the Artifact Ingestion Agent

1. Open ChatGPT Work (or another agent environment with an authenticated, interactive browser and file-generation capability).
2. Attach `RUN-ALL.md`, or attach `AGENT-PROMPT.md` and `input-links.json` separately.
3. Send the following message:

> Run the Artifact Ingestion Agent described in the attached kit. Process all 14 links in input-links.json using your browser. Inspect the current GitHub repository before preparing changes. Return the GitHub-ready ZIP and private review summary. Do not publish or change sharing permissions. Ask me to sign in only if needed.

The first run is a backfill: 12 Claude artifacts and two NotebookLM notebooks are already registered provisionally. Update those entries, rather than duplicating them. For future runs, supply additional URLs with the same instructions; the agent should create new records where needed.

No application installation or API key is required for this kit itself. Actual execution requires an agent with browser access, access to the repository, screenshot capture and file creation. The kit does not grant those capabilities or establish a scheduled task. Authentication and source access may require your assistance.
