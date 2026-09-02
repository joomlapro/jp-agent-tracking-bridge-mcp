"""JP Agent Tracking Bridge — Google Tools MCP server.

Single agent-side integration for GTM + GA4. It forwards *named* operations to
the JPro control-plane gateway over HTTPS. The gateway resolves the customer's
OAuth connection (by opaque connection_id) and makes the Google API call
server-side — so access/refresh tokens, the client secret, and the encryption
key NEVER reach this process or the model.

Environment (all optional; per-call args override):
  JPTB_GATEWAY_URL      default https://jpro.studio/oauth/jp-agent-tracking-bridge/google-tools.php
  JPTB_CONNECTION_ID    the connection_id from "Connect Google"
  JPTB_SESSION_TOKEN    the Bridge session token from "Start Tagging" bootstrap
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
import warnings

# The mcp library's FastMCP `Settings` model declares a `lifespan` field whose
# annotation references `FastMCP[...]` before it is defined
# (mcp/server/fastmcp/server.py). Pydantic therefore emits a harmless
# IncompleteFieldDefinitionWarning at import time. It is upstream (not our code)
# and cosmetic (lifespan defaults to None), so suppress it.
warnings.filterwarnings(
    "ignore",
    message=r"Field 'lifespan' has an incomplete definition",
)

from mcp.server.fastmcp import FastMCP

GATEWAY = os.environ.get(
    "JPTB_GATEWAY_URL",
    "https://jpro.studio/oauth/jp-agent-tracking-bridge/google-tools.php",
)
DEFAULT_CONN = os.environ.get("JPTB_CONNECTION_ID", "")
DEFAULT_SESSION = os.environ.get("JPTB_SESSION_TOKEN", "")

mcp = FastMCP(
    "jptb-google-tools",
    instructions=(
        "Google Tag Manager + Google Analytics via the customer's own OAuth "
        "connection (no service account). All write operations target the "
        "customer's configured container; NEVER alter unrelated GTM resources. "
        "gtm_publish_version must ONLY be called after explicit user approval. "
        "GA4 realtime has minutes-scale latency: an empty run_realtime_report "
        "is NOT proof an event was dropped. Never declare an event dropped "
        "before waiting at least 5 minutes after the last browser event AND "
        "confirming realtime is live with a unique direct /g/collect canary "
        "hit. Never add a Custom HTML tag that calls gtag('event','<same-name>') "
        "- it re-pushes to dataLayer and causes infinite recursion. See "
        "docs/GA4-LATENCY.md for the full verification checklist."
    ),
)


def _call(action: str, params: dict | None = None, connection_id: str | None = None, session_token: str | None = None) -> dict:
    conn = connection_id or DEFAULT_CONN
    sess = session_token or DEFAULT_SESSION
    if not conn:
        return {"ok": False, "error": "missing_connection_id", "message": "Pass connection_id or set JPTB_CONNECTION_ID."}
    if not sess:
        return {"ok": False, "error": "missing_session_token", "message": "Pass session_token or set JPTB_SESSION_TOKEN."}

    payload = json.dumps({
        "action": action,
        "connection_id": conn,
        "session_token": sess,
        "params": params or {},
    }).encode("utf-8")

    req = urllib.request.Request(GATEWAY, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
    except Exception as e:  # network/DNS/SSL failures
        return {"ok": False, "error": "gateway_unreachable", "message": str(e)}

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"ok": False, "error": "gateway_invalid_response", "raw": raw[:1000]}


def _p(params: dict, **kw) -> dict:
    params = dict(params or {})
    params.update(kw)
    return params


# ---------------------------------------------------------------------------
# GTM — read
# ---------------------------------------------------------------------------

@mcp.tool()
def gtm_list_accounts(connection_id: str | None = None, session_token: str | None = None) -> dict:
    """List GTM accounts accessible to the connected Google user."""
    return _call("gtm.list_accounts", None, connection_id, session_token)


@mcp.tool()
def gtm_list_containers(account_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """List containers in a GTM account."""
    return _call("gtm.list_containers", {"account_id": account_id}, connection_id, session_token)


@mcp.tool()
def gtm_get_container(account_id: str, container_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Get a single GTM container's details."""
    return _call("gtm.get_container", {"account_id": account_id, "container_id": container_id}, connection_id, session_token)


@mcp.tool()
def gtm_list_workspaces(account_id: str, container_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """List workspaces in a GTM container."""
    return _call("gtm.list_workspaces", {"account_id": account_id, "container_id": container_id}, connection_id, session_token)


@mcp.tool()
def gtm_list_tags(account_id: str, container_id: str, workspace_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """List tags in a GTM workspace (inspect-first; do not touch unrelated tags)."""
    return _call("gtm.list_tags", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id}, connection_id, session_token)


@mcp.tool()
def gtm_list_triggers(account_id: str, container_id: str, workspace_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """List triggers in a GTM workspace."""
    return _call("gtm.list_triggers", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id}, connection_id, session_token)


@mcp.tool()
def gtm_list_variables(account_id: str, container_id: str, workspace_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """List variables in a GTM workspace."""
    return _call("gtm.list_variables", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id}, connection_id, session_token)


@mcp.tool()
def gtm_list_versions(account_id: str, container_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """List version headers (published + drafts) of a GTM container."""
    return _call("gtm.list_versions", {"account_id": account_id, "container_id": container_id}, connection_id, session_token)


@mcp.tool()
def gtm_get_version(account_id: str, container_id: str, version_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Get a single GTM container version's full content."""
    return _call("gtm.get_version", {"account_id": account_id, "container_id": container_id, "version_id": version_id}, connection_id, session_token)


@mcp.tool()
def gtm_resolve(public_id: str | None = None, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Resolve a GTM container publicId (e.g. GTM-XXXX) to account_id/container_id/workspace_id. Defaults to the customer's configured container."""
    return _call("gtm.resolve", {"public_id": public_id} if public_id else None, connection_id, session_token)


# ---------------------------------------------------------------------------
# GTM — write
# ---------------------------------------------------------------------------

@mcp.tool()
def gtm_create_tag(account_id: str, container_id: str, workspace_id: str, tag: dict, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Create a GTM tag (full tag object). Use predictable JPTB naming; reuse/update an equivalent existing JPTB tag instead of duplicating."""
    return _call("gtm.create_tag", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id, "tag": tag}, connection_id, session_token)


@mcp.tool()
def gtm_update_tag(account_id: str, container_id: str, workspace_id: str, tag_id: str, tag: dict, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Update an existing GTM tag by id."""
    return _call("gtm.update_tag", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id, "tag_id": tag_id, "tag": tag}, connection_id, session_token)


@mcp.tool()
def gtm_create_trigger(account_id: str, container_id: str, workspace_id: str, trigger: dict, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Create a GTM trigger (full trigger object)."""
    return _call("gtm.create_trigger", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id, "trigger": trigger}, connection_id, session_token)


@mcp.tool()
def gtm_update_trigger(account_id: str, container_id: str, workspace_id: str, trigger_id: str, trigger: dict, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Update an existing GTM trigger by id."""
    return _call("gtm.update_trigger", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id, "trigger_id": trigger_id, "trigger": trigger}, connection_id, session_token)


@mcp.tool()
def gtm_create_variable(account_id: str, container_id: str, workspace_id: str, variable: dict, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Create a GTM variable (full variable object)."""
    return _call("gtm.create_variable", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id, "variable": variable}, connection_id, session_token)


@mcp.tool()
def gtm_update_variable(account_id: str, container_id: str, workspace_id: str, variable_id: str, variable: dict, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Update an existing GTM variable by id."""
    return _call("gtm.update_variable", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id, "variable_id": variable_id, "variable": variable}, connection_id, session_token)


@mcp.tool()
def gtm_create_version(account_id: str, container_id: str, workspace_id: str, name: str | None = None, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Create a GTM container version from a workspace (does NOT publish)."""
    return _call("gtm.create_version", {"account_id": account_id, "container_id": container_id, "workspace_id": workspace_id, "name": name}, connection_id, session_token)


@mcp.tool()
def gtm_publish_version(account_id: str, container_id: str, version_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Publish a prepared GTM version to live. PRIVILEGED: only call after explicit user approval."""
    return _call("gtm.publish_version", {"account_id": account_id, "container_id": container_id, "version_id": version_id}, connection_id, session_token)


# ---------------------------------------------------------------------------
# GA4 — read-only
# ---------------------------------------------------------------------------

@mcp.tool()
def ga4_list_accounts(connection_id: str | None = None, session_token: str | None = None) -> dict:
    """List GA4 account/property summaries accessible to the connected Google user."""
    return _call("ga4.list_accounts", None, connection_id, session_token)


@mcp.tool()
def ga4_get_property(property_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Get a GA4 property's details (by numeric property id, not measurement id)."""
    return _call("ga4.get_property", {"property_id": property_id}, connection_id, session_token)


@mcp.tool()
def ga4_list_data_streams(property_id: str, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """List data streams for a GA4 property."""
    return _call("ga4.list_data_streams", {"property_id": property_id}, connection_id, session_token)


@mcp.tool()
def ga4_run_realtime_report(property_id: str, report: dict, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Run a GA4 realtime report (read-only). report = {dimensions:[{name}], metrics:[{name}], ...}.

    IMPORTANT: realtime has minutes-scale ingestion latency. An empty result is
    NOT proof an event was dropped. Wait at least 5 minutes after the last event
    and/or calibrate with a unique direct /g/collect canary hit before concluding.
    See docs/GA4-LATENCY.md.
    """
    return _call("ga4.run_realtime_report", {"property_id": property_id, "report": report}, connection_id, session_token)


@mcp.tool()
def ga4_run_report(property_id: str, report: dict, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Run a GA4 standard report (read-only). report = {dateRanges:[{startDate,endDate}], dimensions, metrics, ...}."""
    return _call("ga4.run_report", {"property_id": property_id, "report": report}, connection_id, session_token)


@mcp.tool()
def ga4_resolve(measurement_id: str | None = None, connection_id: str | None = None, session_token: str | None = None) -> dict:
    """Resolve a GA4 measurement id (e.g. G-XXXX) to numeric property_id + stream. Defaults to the customer's configured measurement id."""
    return _call("ga4.resolve", {"measurement_id": measurement_id} if measurement_id else None, connection_id, session_token)


_BANNER = """\
  JPro Studio
------------------

JP Agent Tracking Bridge MCP

Google Analytics + Tag Manager
for AI Agents

\u2713 Installation complete.
\u2713 MCP server ready
\u2713 Secure Google OAuth
\u2713 No service account required

Waiting for MCP client. This window stays open while the server is running.
Started manually? Press Ctrl+C, then continue with MCP client setup.
"""


def _banner() -> None:
    # Human-readable output goes to stderr so stdout stays reserved for the
    # MCP stdio JSON-RPC protocol. Reconfigure stderr to UTF-8 so the check
    # marks render on any console.
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    print(_BANNER, file=sys.stderr, flush=True)


def main() -> None:
    _banner()
    try:
        mcp.run()
    except KeyboardInterrupt:
        # Normal user-requested shutdown (Ctrl+C / SIGINT). anyio has already
        # unwound its event loop; print a short note and exit cleanly.
        print("\nJP Agent Tracking Bridge MCP stopped.", file=sys.stderr, flush=True)
        sys.exit(0)


if __name__ == "__main__":
    main()
