# Goldfish

Open-source, zero-dependency project tracker and background launch agent for people working across multiple machines and multiple AIs.

**Start here: `goldfish waiting`.** It lists the AI threads that stopped and wait for you, on all your computers. Each one shows the exact question that you did not answer.

It does four things automatically:

0. Finds Claude Code and Codex threads that ended with a question, a request or a crash, and that nobody answered for two hours. It reads the session files on your own disk. It uses no AI and no tokens.
1. Runs a lightweight background agent every 15 minutes (`launchd` on macOS, `systemd --user` on Linux) to scan your git repos for branch, dirty files, and last commit date.
2. Adds a compact `goldfish` badge to every terminal prompt (for example `[goldfish:my-app:wip/oakland*]`) so you always see what project and branch you are in.
3. Serves a single-page visual board on localhost port `4747` and prints a Markdown board in chat or terminal.

## Supported Machines

- macOS (Mac minis including `oakland` / `alexs-mac-mini`, MacBook Pros) via `launchd`
- Omarchy (Linux Rust build) via `systemd --user`
- Linux Mint (HP Victus laptop) via `systemd --user`

## Supported AIs

- Gemini
- Grokbot
- ChatGPT
- Claude
- Hermes

Copy `prompts/UNIVERSAL_AI_INSTRUCTIONS.md` once into the global custom instructions of each AI so you never have to say "goldfish" manually.

## Quick Start: Publish This Repo to GitHub

From inside the `goldfish` folder:

```bash
gh auth login
gh repo create goldfish --public --source=. --remote=origin --push
```

## Deploy on macOS (Mac minis and MacBook Pros)

```bash
git clone <YOUR_GOLDFISH_REPO_URL> ~/dev/personal/goldfish
cd ~/dev/personal/goldfish
chmod +x scripts/install-macos.sh bin/goldfish
./scripts/install-macos.sh
```

Ensure `~/.local/bin` is on your `PATH` (add to `~/.zshrc`):

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Open a new terminal. Your prompt will now show `[goldfish]` (or `[goldfish:<repo>:<branch>*]` inside a git repo).

Test the agent immediately:

```bash
goldfish scan
goldfish board
goldfish serve
```

## Deploy on Omarchy (Linux Rust build)

```bash
git clone <YOUR_GOLDFISH_REPO_URL> ~/dev/personal/goldfish
cd ~/dev/personal/goldfish
chmod +x scripts/install-linux.sh bin/goldfish
./scripts/install-linux.sh
```

Check that the timer is active:

```bash
systemctl --user status goldfish-scan.timer
systemctl --user list-timers goldfish-scan.timer
```

Ensure `~/.local/bin` is in your `PATH`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

## Deploy on Linux Mint (HP Victus laptop)

Same installer as Omarchy:

```bash
git clone <YOUR_GOLDFISH_REPO_URL> ~/dev/personal/goldfish
cd ~/dev/personal/goldfish
chmod +x scripts/install-linux.sh bin/goldfish
./scripts/install-linux.sh
```

Check that Python 3 is installed (`python3 --version`). If missing:

```bash
sudo apt update && sudo apt install -y python3 git
```

## Configuration (`~/.config/goldfish/config.json`)

The installer copies `config.example.json` to `~/.config/goldfish/config.json`. Edit `scan_dirs` to match the folders where your repos live:

```json
{
  "machine_name": "oakland",
  "scan_dirs": ["~/dev", "~/projects", "~/Developer"],
  "stale_days": 5,
  "port": 4747,
  "sync_repo": ""
}
```

Setting `machine_name` explicitly prevents duplicate entries when a hostname changes (for example, `oakland` instead of `alexs-mac-mini`).

## One waiting list for all computers

Pick one computer that is always on as the hub. In its `config.json`, list the ssh names of the others:

```json
{ "machine_name": "Mac mini", "machines": ["macbook", "hp"], "viewers": ["macbook"] }
```

Every 15 minutes the hub collects the lists over ssh, and sends the full list to the `viewers`. Nothing goes to a cloud service.

- `goldfish waiting` shows the list. `goldfish waiting --all` shows everything.
- `goldfish done ID` closes a thread. It comes back only if the thread changes.
- Your prompt shows the count, for example `[goldfish:my-app:main 7 waiting]`.
- On a Mac, one notification a day comes at `nudge_hour`. Use `-1` to turn it off.

It hides long keys and passwords in the text that it shows. It cannot see chats that live only on a website, such as Gemini, Grokbot, or ChatGPT and Claude in the browser.

## Optional: Cross-Machine Sync via Git

Create a private repo (for example `goldfish-state`), clone it to `~/dev/personal/goldfish-state`, and set `"sync_repo": "~/dev/personal/goldfish-state"` in `~/.config/goldfish/config.json`.

Then run:

```bash
goldfish sync
```

Each machine writes its own `state-<machine>.json` file so machines never overwrite each other.

## Manual Checkpoint Command

To record which AI owns a project and the next concrete step:

```bash
goldfish set --project "My App" --status Active --ai Claude --next "Fix OAuth callback"
```

## What Could Break (Troubleshooting)

- `goldfish: command not found`: `~/.local/bin` is not in your `PATH`. Add `export PATH="$HOME/.local/bin:$PATH"` to `~/.zshrc` or `~/.bashrc` and restart your terminal.
- macOS LaunchAgent not running: check logs at `~/.config/goldfish/goldfish.err.log` and run `launchctl list | grep goldfish`.
- Linux timer stops after logout (Omarchy or Mint): run `loginctl enable-linger $USER` if you want timers active when no desktop session is open.
- Terminal prompt shows raw `$(_goldfish_prompt)`: in zsh, ensure `setopt PROMPT_SUBST` is enabled (the included `scripts/shell-hook.sh` turns it on automatically).
- Duplicate project rows across hostname aliases: set `"machine_name"` explicitly in `~/.config/goldfish/config.json`.
- Empty board after `goldfish scan`: verify the folders in `scan_dirs` actually exist and contain `.git` directories.

## License

MIT
