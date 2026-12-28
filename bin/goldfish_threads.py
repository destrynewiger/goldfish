"""Find AI threads on this computer that stopped and wait for a person.

Reads the session files that Claude Code (terminal and desktop) and Codex already keep.
Nothing leaves the computer unless you list it as a hub or a viewer in config.json.
"""

import glob
import hashlib
import json
import os
import re
import time

HOME = os.path.expanduser("~")
QUIET_HOURS = 2      # A thread this fresh may still be running.
MAX_AGE_DAYS = 30
TAIL = 900           # An ask sits at the end of a reply.

ASK = re.compile(
    r"\b(need(s|ed)? (you|your|a yes|approval|permission|input)|your (yes|approval|call|decision|go-ahead|input)|"
    r"waiting (for|on) you|blocked|say (yes|the word|go)|approve|sign in|log in|let me know|tell me|reply with|"
    r"want me to|should i|would you like|do you want|which (one|option)|confirm|send me|paste)\b", re.I)
NOT_ASK = re.compile(r"\b(I (did not|didn't|won't|will not|cannot|can't) (sign|log|approve|confirm|paste)|if you want|ask for any)\b", re.I)
SECRET = re.compile(r"(?i)((?:password|passcode|secret|token|api[ _-]?key|code)\s*(?:is|:|=)\s*)\S+|\b(?=\S*\d)[A-Za-z0-9_\-]{24,}\b")
SKIP_ENTRY = ("sdk-cli", "sdk-ts", "sdk-py")   # Jobs that a script started. Nobody waits for these.


def clean(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = SECRET.sub(lambda m: (m.group(1) or "") + "[hidden]", text)
    return re.sub(r"[*_`#>|]+", "", text)


def the_ask(text):
    """The last sentence that asks for something, or None when the reply just reports."""
    text = clean(text)[-TAIL:]
    parts = [re.sub(r"\s+", " ", p).strip(" -") for p in re.split(r"(?<=[.?!])\s+|\n+", text)]
    parts = [p for p in parts if len(p) > 8]
    for want in (lambda p: p.endswith("?"), lambda p: ASK.search(p) and not NOT_ASK.search(p)):
        hits = [p for p in parts if want(p)]
        if hits:
            return hits[-1][:220]
    return None


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") in ("text", "output_text", "input_text"))
    return ""


def lines(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if isinstance(d, dict):
                yield d


def read_claude(path):
    t = {"ai": "Claude", "title": "", "cwd": "", "last": None, "text": "", "first": "", "skip": False}
    for d in lines(path):
        kind = d.get("type")
        if kind in ("custom-title", "ai-title"):
            t["title"] = d.get("customTitle") or d.get("aiTitle") or d.get("title") or t["title"]
        if kind not in ("user", "assistant") or d.get("isSidechain") or d.get("isMeta"):
            continue
        t["skip"] = t["skip"] or d.get("entrypoint") in SKIP_ENTRY
        t["cwd"] = d.get("cwd") or t["cwd"]
        said = text_of((d.get("message") or {}).get("content"))
        t["last"] = kind
        if kind == "assistant":
            t["text"] = said or t["text"]
        elif said and not said.lstrip().startswith("<"):
            t["first"] = t["first"] or said
            t["text"] = ""
    return t


def read_codex(path):
    t = {"ai": "Codex", "title": "", "cwd": "", "last": None, "text": "", "first": "", "skip": False}
    for d in lines(path):
        p = d.get("payload") or {}
        if not isinstance(p, dict):
            continue
        if d.get("type") == "session_meta":
            t["cwd"] = p.get("cwd") or ""
            t["skip"] = p.get("source") == "exec" or isinstance(p.get("source"), dict)
        elif p.get("type") == "message" and p.get("role") in ("user", "assistant"):
            said = text_of(p.get("content"))
            if p["role"] == "assistant":
                t["last"], t["text"] = "assistant", said or t["text"]
            elif said and not said.lstrip().startswith("<") and not said.startswith("# AGENTS"):
                t["last"], t["first"], t["text"] = "user", t["first"] or said, ""
    return t


def scan(machine, done, now=None):
    now = now or time.time()
    found = []
    sources = [(p, read_claude) for p in glob.glob(HOME + "/.claude/projects/*/*.jsonl")]
    sources += [(p, read_codex) for p in glob.glob(HOME + "/.codex/sessions/**/*.jsonl", recursive=True)]
    for path, reader in sources:
        try:
            when = os.path.getmtime(path)
            if not QUIET_HOURS * 3600 < now - when < MAX_AGE_DAYS * 86400:
                continue
            t = reader(path)
        except OSError:
            continue
        if t["skip"] or not t["last"] or not (t["first"] or t["title"]) or t["cwd"].startswith(("/tmp", "/private/tmp")):
            continue
        if t["last"] == "user":
            why, ask = "cut off", "The AI stopped in the middle. Open it and say: continue."
        else:
            why, ask = "needs you", the_ask(t["text"])
            if not ask:
                continue
        tid = hashlib.sha1((machine + path).encode()).hexdigest()[:6]
        if done.get(tid, 0) >= int(when):
            continue
        first = re.sub(r"(?s)^\W*Files mentioned by the user.*?My request[^\n]*\n", "", t["first"]) or t["first"]
        title = re.sub(r"\s+", " ", clean(t["title"] or first)).strip()[:90]
        found.append({"id": tid, "why": why, "title": title, "ask": ask, "machine": machine, "ai": t["ai"],
                      "folder": "" if "scratch" in t["cwd"] else t["cwd"].replace(HOME, "~"), "at": int(when)})
    # The same job often runs again and again. Keep the newest thread with the same title.
    best = {}
    for x in sorted(found, key=lambda x: x["at"]):
        old = best.get((x["title"].lower(), x["ai"]))
        x["same"] = (old["same"] + 1) if old else 1
        best[(x["title"].lower(), x["ai"])] = x
    return sorted(best.values(), key=lambda x: -x["at"])


def age(at, now=None):
    h = ((now or time.time()) - at) / 3600
    return f"{h:.0f}h" if h < 48 else f"{h / 24:.0f}d"


def show(items, limit=10):
    if not items:
        print("Nothing waits for you.")
        return
    asks = sum(x["why"] == "needs you" for x in items)
    print(f"{asks} thread(s) wait for your answer. {len(items) - asks} got cut off.\n")
    order = sorted(items, key=lambda x: (x["why"] != "needs you", -x["at"]))
    for x in order[:limit]:
        print(f"{x['id']}  {age(x['at']):>4}  {x['title']}")
        print(f"        {x['ask']}")
        print(f"        {x['ai']} on {x['machine']}" + (f", in {x['folder']}" if x["folder"] else "") + "\n")
    if len(order) > limit:
        print(f"{len(order) - limit} more: goldfish waiting --all")
    print("Finished with one? goldfish done ID [ID...]")

