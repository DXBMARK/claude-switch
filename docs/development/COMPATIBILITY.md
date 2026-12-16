# Compatibility contract — evidence first

Upstream v1.3.0 is an unofficial application. Its internal Desktop layout assumptions are not an Anthropic compatibility contract. Document observed schema/version and unsupported cases before any integration.

| Surface | Expected treatment |
|---|---|
| Git repositories, worktrees, project instructions and owner plans | Keep originals and exact paths; never move, clean, overwrite, or create competing copies |
| Local Code settings, hooks, skills, agents and plugins | Preserve scope and user-selected permissions; inventory without copying secrets |
| Code JSONL transcripts, local memory, file history | Opaque preservation; validate with synthetic fixtures; no inferred record-level edits |
| Desktop Code session indexes and local Cowork state | Version-specific observed formats; preserve account and organization boundaries; unknown formats are read-only |
| Desktop extensions and MCP configuration | Inventory definitions separately from authentication; validate supported setup using official interfaces |
| Cloud chats, account projects, memory, scheduled tasks, connectors | Account-owned; no direct file manipulation or claim of cross-account portability |
| Keychain, cookies, tokens, identity, managed policies and usage limits | Out of scope; never read, copy, modify or test these stores |
| LevelDB, SQLite, runtime VM data, unknown binary caches | Treat as opaque and out of scope until documented, supported safe handling is established |

Official references:
- https://code.claude.com/docs/en/settings
- https://code.claude.com/docs/en/how-claude-code-works
- https://support.claude.com/en/articles/14116274-organize-your-tasks-with-projects-in-claude-cowork
- https://support.claude.com/en/articles/11725091-when-to-use-desktop-and-web-connectors

## Required compatibility tests
Use generated fake records with distinct identities, absent and duplicate IDs, missing or dangling references, invalid JSON and unknown schema versions. Use isolated APFS fixtures for case collisions, Unicode normalization, permissions, xattrs/ACLs, symlinks, hardlinks, interrupted operations, disk-full and recovery. Require separate read-only validation of each supported Desktop/Code/Cowork release before claiming support. Never run live application or sign-in operations in this harness.
