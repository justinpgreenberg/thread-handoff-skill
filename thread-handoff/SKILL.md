---
name: thread-handoff
description: Save and resume compact cross-thread work state for Codex or Claude Code. Use when a thread is getting long, compaction is filling quickly, token/context use is rising, the user wants to start a fresh thread without losing continuity, or the user says handoff, checkpoint, resume, compact, continue in a new thread, token drain, context drain, or pick up where we left off.
---

# Thread Handoff

Use this skill to move durable context out of the chat transcript and into a small project file a fresh thread can read.

## Principle

Do not make the next thread read the whole past. Give it one current-state snapshot, exact paths, active decisions, and the next actions.

Prefer:

- project-root `.agent/CURRENT_HANDOFF.md` as the first file a new thread reads;
- project-root `.agent/handoffs/YYYY-MM-DD-HHMMSS-<slug>.md` as the archive;
- short final replies that point to the handoff instead of repeating it.

If no project root is clear, use the current working directory. If the current directory is a scratch or dated session folder, ask for the canonical project path unless the user only wants a scratch handoff.

## Save A Handoff

1. Identify the project root.
   - Prefer `git rev-parse --show-toplevel`.
   - Otherwise use the current working directory or the user-supplied path.
2. Refresh live state before writing.
   - Run `git status -sb` when the project is a Git repo.
   - Capture branch, current task, files touched, commands/tests run, blockers, decisions, and next 2-5 actions.
3. Use the actual visible thread title for `--thread-name`.
   - Prefer the title shown in the app/sidebar.
   - If the visible title is unavailable, infer only when obvious from the user's wording.
   - If unsure, ask one short question: "What should I use as the base thread title?"
   - Do not invent a polished title when the goal is continuity; preserving the real title matters more than making it pretty.
4. Write a compact snapshot.
   - Use `scripts/new_handoff.py` to create/update `.agent/CURRENT_HANDOFF.md` and archive a dated copy.
   - Keep the handoff under roughly 150 lines unless the project is genuinely complex.
   - Preserve extra detail from the last few turns when it affects the next action: exact user instruction, failed command, pending edit, test output, file path, or decision.
5. Tell the user the exact file path, suggested next thread title, and copy-ready starter prompt.

Recommended command:

```powershell
python "<skill-dir>\scripts\new_handoff.py" --project-root "<project-root>" --title "<short task title>" --thread-name "<original thread name>" --status "<done|active|blocked>" --summary "<1-3 sentence current state>" --detail "<specific recent-turn detail the next thread must preserve>"
```

Then edit `.agent/CURRENT_HANDOFF.md` if more precision is needed.

## Resume From Handoff

When starting or resuming from a fresh thread:

1. Read `.agent/CURRENT_HANDOFF.md` first.
2. Read project rules next: `AGENTS.md`, `CLAUDE.md`, `PROJECT_STATUS.md`, or equivalent.
3. Verify the handoff is still current with `git status -sb` and any mentioned health/test command.
4. Continue from the listed next action. Do not replay old analysis unless a referenced artifact is missing or stale.

## Next-Thread Prompt

Give the user this prompt shape:

```text
Thread title: <original thread name> pt <N>

If the app lets you set or rename the conversation title, use exactly: <original thread name> pt <N>

Use $thread-handoff. Read <project-root>\.agent\CURRENT_HANDOFF.md and the project instructions, verify current git status, then continue from the Next Actions section. Pay special attention to the Recent-Turn Detail section. Do not re-summarize old work. If the visible thread title differs from the title above, say so.
```

## What To Put In The Handoff

Use these sections:

- Scope
- Current Status
- Canonical Paths
- Decisions And Preferences
- Files Changed Or Relevant
- Commands And Verification
- Recent-Turn Detail
- Blockers Or Risks
- Next Actions
- Starter Prompt For Next Thread

Keep it factual. Do not include secrets, full logs, long diffs, private tokens, or broad transcript summaries.

Put detail in `Recent-Turn Detail` only when it changes the next action. Examples:

- the user's newest correction overrides the older plan;
- a command failed and needs a specific rerun;
- the next agent must finish an edit already started;
- a file or artifact was just created and must be verified;
- the user asked for a specific naming convention or next-thread title.

## Token Hygiene

When this skill is active, be terse by default:

- summarize tool output instead of pasting long logs;
- write durable state to files, not chat;
- ask before producing long explanations;
- after the handoff exists, final response should be only the path, status, and next-thread prompt.
