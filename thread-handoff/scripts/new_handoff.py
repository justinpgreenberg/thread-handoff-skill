#!/usr/bin/env python3
"""Create a compact agent handoff in a project.

Writes:
  .agent/CURRENT_HANDOFF.md
  .agent/handoffs/YYYY-MM-DD-HHMMSS-<slug>.md
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
from pathlib import Path


def run(cmd: list[str], cwd: Path) -> str:
    try:
        result = subprocess.run(
            cmd,
            cwd=str(cwd),
            text=True,
            capture_output=True,
            timeout=10,
            check=False,
        )
    except Exception as exc:  # pragma: no cover
        return f"unavailable: {exc}"
    out = (result.stdout or "").strip()
    err = (result.stderr or "").strip()
    if result.returncode != 0:
        return err or out or f"command failed with exit code {result.returncode}"
    return out or "(no output)"


def git_root(start: Path) -> Path | None:
    result = run(["git", "rev-parse", "--show-toplevel"], start)
    if result.startswith("unavailable:") or "fatal:" in result.lower():
        return None
    path = Path(result.strip())
    return path if path.exists() else None


def slugify(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return value[:48] or "handoff"


def read_prior_version(current_path: Path) -> tuple[str | None, int | None]:
    if not current_path.exists():
        return None, None
    text = current_path.read_text(encoding="utf-8", errors="replace")
    name_match = re.search(r"^Original Thread Name:\s*`?(.+?)`?\s*$", text, re.M)
    version_match = re.search(r"^Thread Version:\s*`?(\d+)`?\s*$", text, re.M)
    name = name_match.group(1).strip("` ") if name_match else None
    version = int(version_match.group(1)) if version_match else None
    return name, version


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=".", help="Project root or cwd")
    parser.add_argument("--title", required=True, help="Short task title")
    parser.add_argument(
        "--thread-name", default="", help="Original thread name without pt/v suffix"
    )
    parser.add_argument("--version", type=int, default=0, help="Explicit next version")
    parser.add_argument("--status", default="active", help="done, active, or blocked")
    parser.add_argument("--summary", default="", help="Brief current-state summary")
    parser.add_argument(
        "--detail",
        dest="details",
        action="append",
        default=[],
        help="Recent-turn detail to preserve",
    )
    parser.add_argument(
        "--file",
        dest="files",
        action="append",
        default=[],
        help="Changed or relevant file path",
    )
    parser.add_argument(
        "--risk",
        dest="risks",
        action="append",
        default=[],
        help="Blocker, risk, or open decision",
    )
    parser.add_argument("--next", dest="next_actions", action="append", default=[])
    args = parser.parse_args()

    start = Path(args.project_root).expanduser().resolve()
    root = git_root(start) or start
    agent_dir = root / ".agent"
    archive_dir = agent_dir / "handoffs"
    archive_dir.mkdir(parents=True, exist_ok=True)

    now = dt.datetime.now().astimezone()
    stamp = now.strftime("%Y-%m-%d-%H%M%S")
    title_slug = slugify(args.title)
    archive_path = archive_dir / f"{stamp}-{title_slug}.md"
    current_path = agent_dir / "CURRENT_HANDOFF.md"

    prior_name, prior_version = read_prior_version(current_path)
    original_thread_name = args.thread_name.strip() or prior_name or args.title.strip()
    if args.version > 0:
        thread_version = args.version
    elif prior_version:
        thread_version = prior_version + 1
    else:
        thread_version = 2
    next_thread_title = f"{original_thread_name} pt {thread_version}"

    is_git_repo = (root / ".git").exists()
    git_status = run(["git", "status", "-sb"], root) if is_git_repo else "not a git repository"
    branch = run(["git", "branch", "--show-current"], root) if is_git_repo else "n/a"
    head = run(["git", "rev-parse", "--short", "HEAD"], root) if is_git_repo else "n/a"

    next_lines = args.next_actions or [
        "Verify current project state.",
        "Continue from the latest user-requested task.",
        "Update this handoff before ending a long thread.",
    ]
    details = args.details or [
        "No extra recent-turn detail was supplied. Rely on Current Status and Next Actions.",
    ]
    files = args.files or ["None supplied."]
    risks = args.risks or ["None recorded."]
    starter_prompt = (
        f"Thread title: {next_thread_title}\n\n"
        "If the app lets you set or rename the conversation title, use exactly: "
        f"{next_thread_title}\n\n"
        f"Use $thread-handoff. Read {current_path} and the project instructions, "
        "verify current git status, then continue from the Next Actions section. "
        "Pay special attention to Recent-Turn Detail. Do not re-summarize old work. "
        "If the visible thread title differs from the title above, say so."
    )

    body = f"""# Agent Thread Handoff

Updated: {now.isoformat(timespec="seconds")}
Project Root: `{root}`
Status: `{args.status}`
Original Thread Name: `{original_thread_name}`
Thread Version: `{thread_version}`
Suggested Next Thread Title: `{next_thread_title}`
Branch: `{branch}`
HEAD: `{head}`

## Scope

{args.title}

## Current Status

{args.summary or "Active work state captured for a fresh thread."}

## Canonical Paths

- Project root: `{root}`
- Current handoff: `{current_path}`
- Handoff archive: `{archive_path}`

## Decisions And Preferences

- Continue from this file instead of reconstructing the prior chat transcript.
- Keep outputs concise; write durable state here when the thread gets long.
- Preserve unrelated user changes and verify before claiming completion.

## Files Changed Or Relevant

{chr(10).join(f"- {item}" for item in files)}

## Commands And Verification

```text
git status -sb
{git_status}
```

## Recent-Turn Detail

{chr(10).join(f"- {item}" for item in details)}

## Blockers Or Risks

{chr(10).join(f"- {item}" for item in risks)}

## Next Actions

{chr(10).join(f"- {item}" for item in next_lines)}

## Starter Prompt For Next Thread

```text
{starter_prompt}
```
"""

    current_path.write_text(body, encoding="utf-8")
    archive_path.write_text(body, encoding="utf-8")
    print(f"Wrote current handoff: {current_path}")
    print(f"Wrote archive handoff: {archive_path}")
    print(f"Suggested next thread title: {next_thread_title}")
    print("Starter prompt:")
    print(starter_prompt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
