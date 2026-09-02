# Hermes setup

Register the JP Agent Tracking Bridge MCP once, then point it at a customer job.

## 1. Optional manual check

```bash
uvx --from 'git+https://github.com/joomlapro/jp-agent-tracking-bridge-mcp.git' jptb-google-tools
```

This starts the server, so it intentionally stays open while waiting for Hermes. Once
the startup banner appears, the setup is complete; press **Ctrl+C** before continuing.
You can skip this check because Hermes starts the same command automatically.

## 2. Register in Hermes

Add to `mcp_servers` in your Hermes config (fill in the two env values per job):

```yaml
mcp_servers:
  jptb-google-tools:
    command: uvx
    args:
      - --from
      - git+https://github.com/joomlapro/jp-agent-tracking-bridge-mcp.git
      - jptb-google-tools
    env:
      JPTB_CONNECTION_ID: "<connection id>"
      JPTB_SESSION_TOKEN: "<session token>"
    enabled: true
```

`connection_id` comes from **Connect Google** in the site's JP Agent Tracking Bridge admin
(also returned by the Bridge `GET /google` endpoint after bootstrap). `session_token` comes
from **Start Tagging**.

## 3. Use

Start Tagging → give the agent the connection → talk normally. Stop Tagging when done.

No service account, no JSON credentials, no Google Cloud setup.
