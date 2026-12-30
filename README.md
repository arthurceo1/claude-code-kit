# Claude Code Kit

A complete, copy-ready Claude Code setup: the global `CLAUDE.md`, a per-project `CLAUDE.md`
template, a response style, two fixed reviewers (sub-agents), five skills, two hooks, a status
line, memory and a session journal. Battle-tested over ~7 months, about fifteen projects and
several parallel sessions, by a non-technical founder.

No personal information, no business data: only structure and rules, with `<...>` placeholders
for you to fill in.

## Download

- Everything at once: **[claude-code-kit.zip](../../archive/refs/heads/main.zip)** (the green
  "Code" button, then "Download ZIP", does the same thing).
- A single file that contains everything: [`FULL-KIT.md`](FULL-KIT.md) (paste it to Claude).

## One-sentence install (copy-paste into Claude Code)

Unzip the kit, open Claude Code in the unzipped folder, and paste this:

```
This folder is a Claude Code configuration kit (read INSTALL-GUIDE.md first).
Install it for me: copy each file to its destination (~/.claude/CLAUDE.md,
~/.claude/output-styles/, ~/.claude/agents/, ~/.claude/skills/, ~/.claude/hooks/,
~/.claude/statusline.sh, ~/.claude/scripts/heavy-job.sh, ~/.claude/session-log.md, and
memory/MEMORY.md into my memory folder). Adapt every file to my language: translate the
rules, skills, sub-agents, hook comments and messages into the language I write to you in
(keep file names, code, commands, the `name:` values in front matter and the TYPECHECK_MAP as they are). If a file already exists, do not overwrite
it: propose a section-by-section merge, especially for settings.json (merge env,
autoCompactWindow, permissions.deny, hooks, statusLine with what I already have). Make the
.py and .sh files executable. Then ask me the questions needed to fill in the <...> in
~/.claude/CLAUDE.md (who I am, my language, my projects with their push policy, my cost
thresholds) and the TYPECHECK_MAP in hooks/git_guard.py. Finish by checking that
security-reviewer and logic-reviewer show up in /agents and that ship-to-prod shows up in the
skills list, then give me a recap of what is installed and what is left to customize.
```

If you already have a configuration, replace "Install it for me" with "Compare it to my current
configuration and propose, point by point, what is worth adopting".

## New: Guide V2, the agent system

[`GUIDE-V2.md`](GUIDE-V2.md) ([en français](GUIDE-V2.fr.md)) goes from "a Claude that answers" to "a Claude that works":
one agent per domain, what wakes it, the autonomy it earns, and a loop that turns every mistake into a proven rule. The
tools and templates are in `agent-system/`; `FULL-KIT.md` does not contain them.

## What is inside

| Folder / file | Destination | Role |
|---|---|---|
| `CLAUDE.md` | `~/.claude/CLAUDE.md` | Cross-project rules, loaded every session |
| `CLAUDE-project.template.md` | `<repo>/CLAUDE.md` | One project's context (stack, pitfalls, push policy) |
| `output-styles/personal-style.md` | `~/.claude/output-styles/` | Answer first, bullets, questions at the end, never walls of prose |
| `agents/` | `~/.claude/agents/` | `security-reviewer` and `logic-reviewer`, the two fresh-context reviewers; `advisor` and `contradictor`, read-only |
| `agent-system/` | `~/.claude/agent-system/` | Guide V2: templates and five small tools (autonomy, errors, shared board, wake, watchdog) |
| `skills/` | `~/.claude/skills/` | `ship-to-prod`, `verify-for-real`, `resume-after-interruption`, `multi-agent-audit`, `first-principles` |
| `hooks/` | `~/.claude/hooks/` | `git_guard.py` (stash, reset, clean, force push, typecheck before push) and `context_guard.py` (reminder at 60% context) |
| `statusline.sh` | `~/.claude/` | Folder, model, context %, session cost (`jq` required) |
| `scripts/heavy-job.sh` | `~/.claude/scripts/` | One heavy job at a time on a shared machine |
| `memory/` | your memory folder | Index + two example notes (the format matters more than the content) |
| `session-log.md` | `~/.claude/` | Journal: one line per session, newest on top, 14 days |
| `settings.json` | `~/.claude/settings.json` | TO MERGE: style, variables, compaction, deny-list, hooks, status line |
| `INSTALL-GUIDE.md` | to read | The install order, the 8 most expensive mistakes |
| `FULL-KIT.md` | paste to Claude | The whole kit in a single file |

## If you already received the guide "How We Work With Claude Code"

The guide explains the why; this kit is the what, up to date as of October 2026. What changed
since the guide: cross-review by another model is replaced by two fixed Claude sub-agents, going
to production is a single traced skill, the cost of a session has been measured (98% = re-reading
the context, hence the status line, the context hook and automatic compaction), and the journal
is kept for 14 days. The details are at the top of `FULL-KIT.md`.

## License

Do whatever you want with it. If you improve it, pay it forward.
