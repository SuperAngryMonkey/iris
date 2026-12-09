# DESIGN — iris

The reasoning is in README.md, under "Why this shape". The build history is in [AS-BUILT.md](AS-BUILT.md).

## Goal

Let an AI agent work in a Microsoft 365 mailbox (read, search, thread and draft) with no ability to send unless an administrator deliberately grants it.

## The core decision: remove the capability, don't guard it

- The usual answer is a confirmation prompt. That is a guardrail, and code can be bypassed.
- iris instead requests the delegated Graph scope `Mail.ReadWrite` and never `Mail.Send`. Microsoft Graph rejects a send attempt made with that token, because the consent the user approved never included the permission.
- The security boundary is Microsoft's, not this program's, and it holds even if iris is wrong.
- The trade-off: a human is in the loop on every message, by construction. If you want autonomous sending, iris is the wrong tool.

## Shape

- **`server.py`:** a single stdio MCP server, published on PyPI as `iris-mcp`. It uses MSAL device-code sign-in against your own Entra app registration, with the token cached locally.
- **Several mailboxes:** handled with separate configurations (see README, "More than one mailbox").
- **Drafts:** land in the mailbox's Drafts folder for a human to review and send (README, "Where drafts go").
- **Controls modelled on christian:** a recipient allowlist (`recipients.allow`), an audit log, a `DISABLED` kill switch and a confirm gate.
- **Sending is opt-in at the tenant level** (README, "Enabling send"). An administrator must add `Mail.Send` and accept that trade-off.
- **HTTP variant:** `iris-worker` is a sibling project that runs on Cloudflare for remote MCP clients.

## Intentionally not included

- Sending by default.
- Application (app-only) permissions. iris is delegated only, so it acts as the signed-in user and nothing more.
