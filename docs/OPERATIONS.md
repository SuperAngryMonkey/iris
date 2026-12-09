# OPERATIONS — iris

Tenant setup for administrators is in **[ADMIN-DEPLOYMENT.md](ADMIN-DEPLOYMENT.md)**: register the app, turn on public client flows, add `Mail.ReadWrite`, grant admin consent, restrict users, hand out the IDs, revoke.

## Where it runs

On each user's machine, as a stdio MCP server started by the client (for example Claude Desktop).

## Routine

- **Sign-in:** device code, prompted on first use and when the token lapses. The `iris_login` and `iris_login_finish` tools redo it inside a session.
- **Auth state:** the `iris_auth_status` tool.
- **Kill switch:** create the `DISABLED` file to stop all tool calls.
- **Audit:** the `audit.log` file in the install directory.

## Release

1. Bump the version in `pyproject.toml`, `server.py` and `server.json`.
2. Update `docs/CHANGELOG.md`.
3. Tag `vX.Y.Z`. The GitHub Actions workflow publishes to PyPI with Trusted Publishing, so no token is needed.
4. Update the MCP registry entry.

## Revoking access

See ADMIN-DEPLOYMENT.md, "Revoking access". In short: remove the user's assignment or the app's consent in Entra. Their cached token then stops working at the next refresh.
