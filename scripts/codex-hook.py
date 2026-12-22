"""Dispatch a reviewed Codex event to the same Python hook used by Claude Code."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
HEADER = re.compile(r"^\*\*\* (Add File|Update File|Delete File|Move to): (.+)$")


def patch_events(event):
    """Translate the actual patch, including every file and both sides of a move."""
    cwd = Path(event.get("cwd") or ROOT)
    changes = []
    for line in event["tool_input"]["command"].splitlines():
        m = HEADER.fullmatch(line)
        if m:
            kind, name = m.groups()
            changes.append((kind, name, []))
        elif changes and line.startswith("+"):
            changes[-1][2].append(line[1:])
    if not changes:
        raise ValueError("Unrecognized apply_patch input")
    for kind, name, lines in changes:
        data = {"file_path": str(cwd / name)}
        write = kind == "Add File"
        data["content" if write else "new_string"] = "\n".join(lines)
        yield dict(event, tool_name="Write" if write else "Edit", tool_input=data)


def run(script, event):
    result = subprocess.run([sys.executable, "-X", "utf8", str(script)],
                            input=json.dumps(event), encoding="utf-8", stdout=subprocess.PIPE,
                            env=dict(os.environ, CLAUDE_PROJECT_DIR=str(ROOT), PYTHONUTF8="1"))
    if result.returncode:
        raise RuntimeError(f"{script.name} exited {result.returncode}")
    return json.loads(result.stdout) if result.stdout.strip() else {}


def dispatch(script, event):
    if event.get("tool_name") != "apply_patch":
        return run(script, event)
    messages, contexts = [], []
    for change in patch_events(event):
        answer = run(script, change)
        info = answer.get("hookSpecificOutput", {})
        if info.get("permissionDecision") == "deny" or answer.get("decision") == "block":
            return answer
        if answer.get("systemMessage"):
            messages.append(answer["systemMessage"])
        if info.get("additionalContext"):
            contexts.append(info["additionalContext"])
    output = {}
    if messages:
        output["systemMessage"] = "\n".join(messages)
    if contexts:
        output["hookSpecificOutput"] = {"hookEventName": event["hook_event_name"],
                                        "additionalContext": "\n".join(contexts)}
    return output


def main():
    script = ROOT / ".claude/hooks" / sys.argv[1]
    if not re.fullmatch(r"[\w-]+\.py", sys.argv[1]) or script.is_symlink() or not script.is_file():
        raise ValueError("Expected a registered project hook")
    result = dispatch(script, json.load(sys.stdin))
    if result:
        print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, RuntimeError) as exc:
        print(f"Codex hook: {exc}", file=sys.stderr)
        sys.exit(2)
