# Claude Desktop setup

## 1. Install (once)

```bash
uvx --from 'git+https://github.com/joomlapro/jp-agent-tracking-bridge-mcp.git' jptb-google-tools
```

## 2. Register in Claude Desktop

Add to `claude_desktop_config.json` → `mcpServers`:

```json
{
  "mcpServers": {
    "jptb-google-tools": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/joomlapro/jp-agent-tracking-bridge-mcp.git",
        "jptb-google-tools"
      ],
      "env": {
        "JPTB_CONNECTION_ID": "<connection id>",
        "JPTB_SESSION_TOKEN": "<session token>"
      }
    }
  }
}
```

## 3. Use

Start Tagging → give the agent the connection → talk normally. Stop Tagging when done.

No service account, no JSON credentials, no Google Cloud setup.
