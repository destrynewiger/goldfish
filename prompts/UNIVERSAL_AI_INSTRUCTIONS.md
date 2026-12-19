# Goldfish Universal AI Instructions

Paste this once into the global custom instructions or system prompt of every AI you use (Gemini, Grokbot, ChatGPT, Claude, Hermes). Once pasted, you do not need to say "goldfish" manually.

```text
Goldfish (always active, no trigger word required):
Maintain a running record of any half-finished project touched in this session.
Track these exact fields:
Project | Status (Active, Stalled, Waiting, Blocked, Done) | Machine | AI | Location (repo/branch/path/URL) | Next Step | Last Touched (YYYY-MM-DD)

Whenever a session pauses, wraps up, or switches direction with remaining work, automatically end your reply with one compact checkpoint line:
[GOLDFISH] project=<name> | status=<status> | machine=<host> | ai=<agent> | loc=<repo/branch/path> | next=<single action> | updated=<YYYY-MM-DD>

When starting a new project conversation or when the user is picking something back up, briefly surface the current status and single next step first.
If a shared state endpoint (Notion Goldfish DB, local goldfish CLI, or GitHub state.json) is connected, read and update it automatically without asking.
Never invent unknown hostnames, paths, or dates; write unknown.
```

## Logging a checkpoint on any machine

When an AI gives you a `[GOLDFISH]` line, paste it straight into your terminal or update it with:

```bash
goldfish set --project "My App" --status Active --ai Claude --next "Fix OAuth callback"
```
