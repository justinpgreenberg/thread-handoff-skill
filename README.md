# Thread Handoff Skill

Portable thread handoffs for long-running Codex and Claude Code sessions.

Long agent threads eventually get expensive: every turn carries more transcript, compaction summaries grow, and a fresh thread loses useful working context. This skill creates a compact project-local handoff file so a new thread can resume from durable state instead of reconstructing the old chat.

## What It Does

- Writes `.agent/CURRENT_HANDOFF.md` in the project root.
- Archives dated copies under `.agent/handoffs/`.
- Preserves recent-turn details that matter for the next action.
- Records relevant files, risks, git state, and next actions.
- Generates a copy-ready starter prompt for the next thread.
- Suggests continuation titles such as `Original Thread Title pt 2`, then `pt 3`.

It is intentionally simple: one `SKILL.md` plus one Python script.

## Install

For Codex, copy the skill folder into your global skills directory:

```powershell
git clone https://github.com/justinpgreenberg/thread-handoff-skill.git
Copy-Item -Recurse .\thread-handoff-skill\thread-handoff "$env:USERPROFILE\.codex\skills\thread-handoff"
```

For Claude Code, copy it into Claude's skills directory:

```powershell
git clone https://github.com/justinpgreenberg/thread-handoff-skill.git
Copy-Item -Recurse .\thread-handoff-skill\thread-handoff "$env:USERPROFILE\.claude\skills\thread-handoff"
```

Restart your agent app after installing or updating skills.

## Usage

Ask your agent:

```text
Use $thread-handoff and write the current project handoff.
```

The generated handoff includes a starter prompt like:

```text
Thread title: My Project Thread pt 2

If the app lets you set or rename the conversation title, use exactly: My Project Thread pt 2

Use $thread-handoff. Read C:\path\to\project\.agent\CURRENT_HANDOFF.md and the project instructions, verify current git status, then continue from the Next Actions section. Pay special attention to Recent-Turn Detail. Do not re-summarize old work. If the visible thread title differs from the title above, say so.
```

Start a fresh thread with that prompt.

## CLI

The underlying script can be called directly:

```powershell
python .\thread-handoff\scripts\new_handoff.py `
  --project-root "C:\path\to\project" `
  --title "Current task" `
  --thread-name "Original visible thread title" `
  --status active `
  --summary "Brief current state." `
  --detail "The newest user instruction overrides the old plan." `
  --file "src/app.ts" `
  --risk "Needs one final browser check." `
  --next "Run the browser check." `
  --next "Update the handoff before ending."
```

## Safety

The script does not inspect your full chat transcript. The active agent must pass any recent-turn details that matter. Do not put secrets, API keys, full logs, long diffs, or private tokens into a handoff.

The handoff file is written inside your project. Decide whether `.agent/` belongs in git for each repo. For private project state, add it to `.gitignore`.

## Why This Exists

Compaction helps, but it still keeps the conversation as the center of gravity. A handoff file flips the pattern: durable state lives in the project, and the next thread reads only the current snapshot.

That makes long-running agent work easier to resume, easier to audit, and less dependent on a single bloated thread.

## License

MIT
