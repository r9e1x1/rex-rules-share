# Connectors

Which outside systems Claude can read and write. Nothing here is in git; this file says where each is set up.

- **claude.ai connectors** — HubSpot, Slack, n8n, Gmail, Google Calendar, Google Drive, Granola, Lemlist, Instantly,
  Clay and others. Set up once on the claude.ai account (Settings → Connectors). Every session on the Mac and every
  cloud session gets them. A cloud routine gets only the ones named in its `mcp_connections`.
- **Local MCP servers** — `playwright` (browser screenshots, rule 16), in `~/.claude.json`. Mac only.
- **Keys outside connectors** — a HubSpot API key in the macOS Keychain, used only by the checkpoint
  skill's workflow reader (`skills/checkpoint/tools/`). Keep it out of git and out of prompts.
