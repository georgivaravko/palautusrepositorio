---
name: ui-testaus
description: 'Test the application web UI in a browser. Use when the UI has been changed or when asked to test the user interface.'
---
1. Start the application with the command `uv run python src/web.py`; it uses `127.0.0.1:8080`, not port 5000.
2. For testing use Playwright MCP and show the user live what you are doing.
3. Play one game in each game mode.
4. Report if any issues were encountered.