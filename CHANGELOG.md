# Changelog

All notable changes to the JP Agent Tracking Bridge MCP are documented here.

## [Unreleased]

- Add `docs/GA4-LATENCY.md` and latency guidance in the MCP `instructions` and
  the `ga4_run_realtime_report` docstring: GA4 realtime is minutes-slow, so
  wait ≥5 minutes (or calibrate with a direct `/g/collect` canary hit) before
  declaring an event dropped. Also documents the Custom HTML `gtag('event',
  same-name)` recursion footgun and the "one loader per measurement id" rule.

## [0.1.2] — 2026-09-02

- Make the startup banner explicitly confirm that installation is complete.
- Explain that a manually started MCP server intentionally stays open while waiting
  for its client, and that MCP clients normally manage the process automatically.
- Document the standalone `uv tool install` command for users who want installation
  to return directly to the prompt.

## [0.1.1] — 2026-08-21

- Add a startup banner (printed to stderr; stdout stays reserved for MCP protocol).
- Suppress an upstream pydantic `IncompleteFieldDefinitionWarning` (mcp Settings `lifespan` field).
- Graceful Ctrl+C / SIGINT shutdown: no traceback, short "stopped" message.

## [0.1.0] — 2026-08-21

First public beta release.

- Single MCP server (`jptb-google-tools`) exposing GTM + GA4 capabilities.
- GTM read: accounts, containers, workspaces, tags, triggers, variables, versions.
- GTM write: create/update tags, triggers, variables; create container version.
- GTM publish: distinct, approval-gated operation.
- GA4 read-only: accounts, properties, data streams, realtime + standard reports.
- Session-bound access via the customer's Google OAuth connection (no service account).
- `gtm.resolve` / `ga4.resolve` helpers to map public IDs to API resource ids.
