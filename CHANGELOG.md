# Changelog

All notable changes to the JP Agent Tracking Bridge MCP are documented here.

## [0.1.0] — 2026-08-21

First public beta release.

- Single MCP server (`jptb-google-tools`) exposing GTM + GA4 capabilities.
- GTM read: accounts, containers, workspaces, tags, triggers, variables, versions.
- GTM write: create/update tags, triggers, variables; create container version.
- GTM publish: distinct, approval-gated operation.
- GA4 read-only: accounts, properties, data streams, realtime + standard reports.
- Session-bound access via the customer's Google OAuth connection (no service account).
- `gtm.resolve` / `ga4.resolve` helpers to map public IDs to API resource ids.
