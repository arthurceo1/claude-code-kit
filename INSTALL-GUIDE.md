# Claude Code starter kit (v2)

A working structure battle-tested over ~7 months and about fifteen parallel projects. Everything
can be copied as is, everything can be modified. It is not a magic config: it is context written
once so you never have to repeat it, plus a few guardrails that block the mistakes an agent
really makes.

## The rule that explains everything else

**A session forgets everything. The system has to remember.** When Claude gets something wrong,
the question is never "how do I rephrase my prompt" but "where should this lesson have been
written so that it cannot happen?". Five places, from softest to hardest:

| Place | Strength | What for |
|---|---|---|
| The session prompt | none, dies with the session | nothing you want to keep |
| Memory | recalled when relevant | a dated lesson, an audit, a decision |
| `CLAUDE.md` | loaded every session of the project | a permanent convention |
| A skill | loaded when the task matches | a ritual, a procedure, a definition of "done" |
| A hook, a lint rule, a test | **impossible to ignore** | anything that costs money or opens access |

**Promotion rule:** a problem that happens a second time moves down one line. A problem that
costs money goes straight to the bottom. And you never encode the case: you encode the rule.

Good context but still a mistake? Only two cases: it "didn't try hard enough" (didn't read enough,
didn't verify) → raise the effort; it "didn't know enough" → raise the model.

## What is in the kit

| File | Where to put it | What it does |
|---|---|---|
| `CLAUDE.md` | `~/.claude/CLAUDE.md` | Cross-project rules, loaded EVERY session, on all projects |
| `CLAUDE-project.template.md` | `<repo>/CLAUDE.md` | Context for ONE project (stack, pitfalls, conventions, push policy) |
| `output-styles/personal-style.md` | `~/.claude/output-styles/` | Forces the response format (the biggest day-to-day comfort gain) |
| `agents/security-reviewer.md`, `agents/logic-reviewer.md` | `~/.claude/agents/` | The two fixed fresh-context reviewers, called before any push |
| `skills/ship-to-prod/SKILL.md` | `~/.claude/skills/ship-to-prod/` | The single, traced recipe for going to production |
| `skills/verify-for-real/SKILL.md` | `~/.claude/skills/verify-for-real/` | "Done" = a screenshot in a real browser, 0 console errors |
| `skills/resume-after-interruption/SKILL.md` | `~/.claude/skills/resume-after-interruption/` | Resume an interrupted job without redoing or losing anything |
| `skills/multi-agent-audit/SKILL.md` | `~/.claude/skills/multi-agent-audit/` | An audit from 3 to 6 parallel angles, one single dated deliverable |
| `skills/first-principles/SKILL.md` | `~/.claude/skills/first-principles/` | Recompute a cost from its physical floor |
| `hooks/git_guard.py` | `~/.claude/hooks/` | Blocks `git stash` / `reset --hard` / `clean -f` / force push, and any push if the typecheck is not green |
| `hooks/context_guard.py` | `~/.claude/hooks/` | On-screen reminder when context goes past 60% (zero token cost) |
| `statusline.sh` | `~/.claude/` | Status line: folder, model, context %, session cost |
| `scripts/heavy-job.sh` | `~/.claude/scripts/` | One heavy job (typecheck, build, test suite) at a time on the machine |
| `memory/MEMORY.md` + 2 example notes | memory folder (see below) | Index of lessons and the format of a good note |
| `session-log.md` | `~/.claude/` | Journal: one line per session, most recent on top |
| `settings.json` | `~/.claude/settings.json` | Wires everything: style, hooks, deny-list, status line, variables, compaction |

Deliberately ABSENT (too tied to my projects, available on request): the new-product launch skill,
the "new site with the reference design" skill (exact copy of a reference project's components,
only the accent changes), the per-site SEO/GEO skill, the visual deliverable skill (deck, map,
PDF, video from an HTML source), the site-scraping skill.

## Installation (one hour, in this order, each step useful on its own)

1. **Global CLAUDE.md** (the only truly mandatory one)
   ```bash
   cp CLAUDE.md ~/.claude/CLAUDE.md
   ```
   Then fill it in: everything between `<...>` is to be replaced, everything that does not match
   how you work is to be DELETED. Aim for 150 to 250 lines. An 800-line CLAUDE.md that nobody
   follows gets ignored by the model too.

2. **The output style**
   ```bash
   mkdir -p ~/.claude/output-styles
   cp output-styles/personal-style.md ~/.claude/output-styles/
   ```
   Then pick this style in `/config` (or `"outputStyle"` in settings.json). This is what
   prevents walls of prose.

3. **`settings.json`**: MERGE with what you have, block by block (`env`, `autoCompactWindow`,
   `permissions.deny`, `hooks`, `statusLine`). The `bypassPermissions` mode (no more questions)
   only makes sense IF the deny-list and the git hook are in place; otherwise keep the default
   mode.

4. **The hooks**
   ```bash
   mkdir -p ~/.claude/hooks && cp hooks/*.py ~/.claude/hooks/ && chmod +x ~/.claude/hooks/*.py
   ```
   Open `git_guard.py` and fill in `TYPECHECK_MAP` (one line per repo where the typecheck must be
   green before a push; an empty list = the git guards still work). `context_guard.py` needs no
   setup (default threshold 600k = 60% of a one-million window).

5. **The status line** (`jq` required: `brew install jq`)
   ```bash
   cp statusline.sh ~/.claude/ && chmod +x ~/.claude/statusline.sh
   ```

6. **The sub-agents**
   ```bash
   mkdir -p ~/.claude/agents && cp agents/*.md ~/.claude/agents/
   ```
   ⚠️ If you run Claude Code through an app that has its own profile folder (rather than
   `~/.claude` directly), that profile must see `agents/` (symbolic link), just as it already sees
   `skills/` and `CLAUDE.md`. Otherwise the two reviewers never show up in the sub-agent list, and
   you end up retyping their prompt by hand: it happened for a whole month without us noticing.
   Check: `/agents` must list `security-reviewer` and `logic-reviewer`.

7. **The skills**
   ```bash
   mkdir -p ~/.claude/skills
   cp -R skills/* ~/.claude/skills/
   ```
   Check that typing `/` in a session offers `ship-to-prod`.

8. **Memory and the journal**
   Claude Code manages its own memory folder, scoped per repository, with the path given in the
   session's system prompt. To find it:
   ```bash
   ls ~/.claude/projects/
   ```
   Copy `memory/MEMORY.md` into it if it does not exist, and let Claude write the notes.
   `session-log.md` goes in `~/.claude/`. The discipline (what to write, what to delete) is
   already in the CLAUDE.md, "Memory framework" section.

9. **One CLAUDE.md per project**
   ```bash
   cp CLAUDE-project.template.md /path/to/the/repo/CLAUDE.md
   ```
   Or open Claude Code in the repo and run `/init`, then fix by hand.
   ⚠️ CLAUDE.md files STACK as you go up the directory tree: the global one + the parent
   folder's + the repo's. Do not copy the global rules into every project.

10. **The heavy-job queue** (only if several sessions share a machine)
    ```bash
    mkdir -p ~/.claude/scripts && cp scripts/heavy-job.sh ~/.claude/scripts/ && chmod +x ~/.claude/scripts/heavy-job.sh
    ```
    Then, in each project CLAUDE.md, the typecheck command is written
    `bash "$HOME/.claude/scripts/heavy-job.sh" npx tsc --noEmit`.

## The 8 structural mistakes that cost the most

1. **Putting everything in CLAUDE.md.** It is reloaded every session: every useless line is paid
   for every time, and drowns the lines that matter. What is durable goes in CLAUDE.md, what is
   one-off (an audit result, the state of a job) goes in memory.
2. **Putting a code rule in memory instead of the project's CLAUDE.md.** CLAUDE.md climbs up the
   folders, memory is scoped per repository: a rule left in memory is invisible exactly where the
   code gets written.
3. **Writing memories without ever consolidating.** After 2 months the index is 150 lines of
   duplicates and stale lessons, and recall turns into noise.
4. **Believing the model escalates by itself.** A session started on a mid-tier model stays there
   from start to finish. Calling a stronger model, as a fresh-context sub-agent, has to be
   triggered explicitly (architecture decision, recurring bug, review before push).
5. **Taking a "looks fine" for proof.** A check that stops before reaching its target returns an
   empty result, and an empty result reads as green. Ask for concrete proof (the command that ran,
   its exit code, the screenshot, the test that would fail if the bug came back).
6. **Reviewing with an improvised prompt.** Every homemade review has a different prompt, hence a
   different quality, and no trace. Two fixed reviewers, one prompt, one skill that calls them.
7. **Encoding the case instead of the rule.** A guard that enumerates (word list, regex of
   phrasings) never converges under review: every pass finds one more case. After two passes of
   the same kind, change the rule, do not lengthen the list.
8. **Reopening yesterday's session.** It restarts with its context at the maximum and every
   message there costs up to 19 times the price of a message in a fresh session. One topic, one
   session, then you close it.

## What is NOT in this kit and still matters

- **Worktrees** (`git worktree add`) as soon as several sessions run on the same repo. Two
  sessions in the same folder step on each other without warning.
- **`/simplify`** when the code has grown over several iterations, before the review.
- **Homemade lint rules and tests that read the source code** (to lock a business rule in a single
  place): that is code organization, not configuration. The long guide "How We Work With Claude
  Code" (in English, on request) covers these topics.
