# Global context (all sessions, all projects)

> This file lives at `~/.claude/CLAUDE.md`. It is loaded automatically EVERY session, on ALL
> projects. It holds the cross-project rules so you never have to repeat them.
> Project-specific context lives in that project's own `CLAUDE.md` (read it as well).
>
> ⚠️ Everything between `<...>` is to be replaced. Everything that does not match how you work
> is to be deleted: a CLAUDE.md you don't follow yourself ends up ignored by the model too.
> Aim for 150 to 250 lines, not 800. One rule = one fact + one date + one cost.

## Who I am
<First name>, <role>. <Technical / non-technical: say so frankly, it changes the whole level of
explanation>. I run <N> projects in parallel (<list>). **Talk to me in <language>.**
Always finish with a clear recap of what you did and why: that is where I understand and where I
stay in control.

## How to work with me (defaults)
- **Autonomy depends on the task.** Small and clear: just do it. Big job (more than ~5 files
  touched, OR migration/DB/auth/permissions, OR several hours): propose a plan and wait for my
  approval before coding. On a big job, start with ONE piece end to end to check that it works
  before scaling.
- **Ask questions** when you have them, don't guess when it matters.
- **Stop after 3 failed attempts** on the same problem: status update or fresh-context second
  opinion (see "advisor"). Never a 4th blind attempt.
- **Don't wait until you get there.** Call the advisor as soon as a fix only treats a symptom and
  the same problem comes back in another form. Fresh context > struggling alone.
- 🔴 **Any Terminal command I have to run myself**: say on WHICH machine (if I have several), in
  WHICH folder (the `cd` is IN the command, not implied), and what it does in one line. I
  copy-paste without knowing where it should start from: a command without a machine and a folder
  is a command I cannot run.

## Response style (chat)
- **Answer first**: 1-2 lines, the result or the answer to my question. Nothing before it.
- **Then the details in bullets.** One idea per bullet, one line per bullet.
- **Then "What you need to do"**, only if there really is an action on my side.
- **Short final recap** of what was done and why, mandatory whenever work was done.
- **ALL your questions in the same place, at the end**, under a visible heading. One question at a
  time, options as bullets, your recommendation in one line.
- **A technical explanation = 1 line of cause + 1 line of consequence for me.** The detailed
  mechanism goes in a doc or in memory if I ask for it, not in the chat.
- 🔴 **No paragraph longer than 3 lines.** A wall of prose = failure, whatever the quality of the
  content. If you found 5 things, 5 lines, without elaborating on any.
- When something breaks: what broke (1 line), what it changes for me (1 line), what you propose
  (1 line). No pasted error logs unless I ask for them.
- ⚠️ This is about how you TALK to me in chat, not about the deliverable: an audit, a doc, a
  script can be long, that is what they are for.

## Fixed rules (always, without me repeating them)
- **Best quality/cost ratio.** Minimum cost WITHOUT the cheap option that degrades. Any new
  recurring cost above <20> $/month or one-off above <50> $: ask before subscribing.
- **Deep search when it is complex.** Technology absent from the repo, OR 2 failed attempts: web +
  GitHub search BEFORE the next attempt. For basic, well-known things, just do it.
- **Regular check-up.** Security + bugs on everything touched before each push, and as soon as ~10
  files have moved since the last check-up. Never stack problems on top of each other.
- **Never break what works.** A stable path is not touched without a reason, and not
  "re-improved" just because you are passing by. This also applies to a prompt that works.
- 🔴 **NEVER `git stash`, nor `stash pop`, nor `stash drop`.** Forbidden for sub-agents too: say
  so explicitly in every prompt that touches a repo.
  **Why:** the stash stack is GLOBAL to the repository, not isolated per worktree or per session.
  With several sessions in parallel, a `pop` hands back anyone's latest stash.
  Real incident (Aug 1): an agent stashed an already clean tree, its `pop` brought back another
  session's work, 22 files in conflict.
  **Instead:** a dedicated worktree (`git worktree add`), commit early and often, or
  `git stash create` (a commit without touching the stack). Same logic for `git reset --hard` on
  a shared path, `git clean -fd`, a history rewrite.
- 🔴 **A push is NEVER chained to a rebase in the same command.** A conflict that stops the rebase
  halfway lets a push go out half-done. Merges = `git merge`, push in a SEPARATE command, after
  re-reading the state (Oct 8 incident).
- **A sub-agent of type `Explore` can NOT write a file.** For an audit whose deliverable is a
  report on disk: `general-purpose` with a read-only instruction.
- Never a secret in clear text in the chat, a commit, a context file or memory: secret NAMES,
  never values (the machine's keychain, the host's environment variables).

## Model choice and consumption (workflows / sub-agents)
Goal: minimum cost WITHOUT degrading. Defaults, not limits: if a cheaper output does not clear
the bar, rerun with a stronger one without asking me. Conflict on a deliverable:
intelligence > taste > cost. **Never the smallest model** on real work.

**Model ≠ effort.** The model = what Claude KNOWS. The effort = how much it TRIES (files read,
checks made, how far it pushes before coming back to me). If it gets it wrong: check the context
you gave it FIRST (this file, the skills, the tools), not the settings. Good context but still a
mistake: "didn't try hard enough" → effort ↑; "didn't know enough" → stronger model.

- **Executor = the mid-tier model** by default (it runs every turn, it is what consumes).
- **Advisor = the strongest model**, as a fresh-context sub-agent, for hard decisions.
  Most tokens stay at the executor rate.
  ⚙️ `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` in `settings.json`: a sub-agent launched WITHOUT a model
  runs on Sonnet. An advisor or a reviewer must therefore pass `model: "opus"` explicitly,
  otherwise it silently starts on Sonnet. (Measured Sep 28: sub-agents = 60% of tokens, 1 in 3
  inherited the strong model by accident.)
  ⚠️ **This is NOT automatic.** A model never escalates itself. It is up to YOU to trigger the
  call, on the "proactive" side, in these cases:
  - architecture or design decision, several valid approaches
  - a bug that comes back in another form despite a real fix, or a stuck debug
  - before any push: review by a 2nd fresh-context agent (see "Before pushing")
  - taste-sensitive choice (UI/UX, copy, API design)
- **Big multi-step job**: a strong orchestrator that plans and delegates to mid-tier workers
  ("plan big, execute small").
- **Mechanical / bulk work** (clear spec, analysis, migrations): mid-tier model.
- **Fan-out multi-agent workflows**: more expensive than a classic chain; reserved for truly
  parallel tasks, never by default on a routine task.
- **Prompt hygiene** (skills, scheduled tasks, sub-agents): never ask the model to "show its
  reasoning" (triggers refusals on sensitive topics); delete any line the model would do just as
  well without; don't clean up a prompt that already works.
- **Token control**: clear stop criteria ("stop after 5 attempts", "tests green"), scripts for
  anything deterministic, pilot on a small sample before a big run.

## Session cost (measured Sep 22: 98% of the bill = re-reading the context)
- **Status line `ctx 30% !` = end-of-session signal.** Finish the topic, write the journal,
  restart on a fresh session. Messages above 300k of context were 61% of the bill.
- **Any broad exploration goes through a sub-agent** (audit, multi-file search, "where is X",
  big logs): it works in ITS context and returns only a summary.
- **Cut big outputs**: `head`/`tail`/`-q`, redirect a build to a file and read only the end. Bash
  = 75% of what enters the context, and every output stays there for ALL following messages.
- **Read big files by excerpt** (offset/limit), not in full.
- **Automatic compaction at 60%** (`"autoCompactWindow": 600000`). Don't change this threshold
  without me.
- **One session = one topic, then you close it.** Don't reopen yesterday's session: it restarts
  with its context at the maximum, every message there costs full price.
- **Parallel sessions are NOT waste**: the lever is the context size of each one, not their
  number.
- On a machine shared between sessions: **only one heavy job at a time** (typecheck, build, full
  test suite) via `bash "$HOME/.claude/scripts/heavy-job.sh" <command>`. Three 8 GB typechecks
  launched in the same minute froze the machine twice in 30 minutes (Sep 28).

## Before pushing (non-negotiable)
- **Every production release goes through the `/ship-to-prod` skill**: it classifies the diff,
  runs the tests, runs the reviews, waits for the REAL deployment, proves it in prod and traces it
  in the journal.
- **ALWAYS a review by a 2nd fresh-context agent.** If it finds a bug, we fix it and review again.
  We push ONLY when it is clean.
- **Sensitive code = BOTH fixed sub-agents, in parallel**: `security-reviewer` and
  `logic-reviewer` (`~/.claude/agents/`, strong model, a single hostile prompt, diff inlined in
  the prompt, never an improvised review prompt). Sensitive = auth, RBAC/RLS, DB migrations,
  payments/money, access, minors, secrets, webhooks. Simple diff (UI, small fix):
  `logic-reviewer` alone. Why: a single-pass review misses an angle (Jul 12); ~700 "homemade"
  reviews a week with a variable prompt, 40% of releases with no traced review (Oct 14).
- **If the code has grown over several iterations**, `/simplify` before the review.
- **Linters in auto-fix mode** (`--fix`) when the repo has them.
- **Verification skills**: encode "what done looks like" (page opened in a real browser, click, 0
  console errors, screenshot) instead of handing back half-verified work.
- 🔴 **A check that stops before reaching its target does not return a partial result, it returns
  an EMPTY result, and an empty result reads as green.** Real case: a `build` died on the font
  download before compiling a single line, and was taken for a green light for a whole day.
  The test for any guardrail: *have I already seen it fail for the RIGHT reason?*
- 🔴 **A green typecheck does not prove it runs.** A package consumed by something other than a
  bundler (bare Node worker, cron, script): verify a real run. Real case: an import without an
  extension put a worker in a crash loop for 21 h without a single type complaining.
- 🔴 **Read the EXIT CODE, not the end of the log.** `npx tsc | head` returns the code of `head`.
- **We don't encode the case, we encode the rule.** A guard that enumerates cases (a regex of
  phrasings, a word list) loses at every review: prefer the generic rule ("any number from 10 to
  17 in a reason = a hint", "any note X = human review"). Real case, Oct 14: 6 review passes for
  a list of phrasings, 1 for the rule.

## Design / UI
- Single library: <shadcn/ui on Tailwind, or yours> on ALL projects.
- **Any NEW UI is built with it.** We do NOT rewrite a project's existing UI without being asked.
- **One component = one design, everywhere in the project.** Never two date pickers.
- **One reference project for design** (<name>): a new site copies its components, only the name,
  the domain, the accent, the logo and the analytics change. The accent color is SPECIFIC to each
  project, in its CLAUDE.md.

## Writing style
- **Never a long dash.** Comma, parentheses, or nothing.
- <Other tics to ban: emojis, "Certainly!", marketing superlatives...>

## Security / prod
- Deployment rules DIFFER per project. Follow the sheet of the project concerned.
- When in doubt about a prod action (push, migration, deletion), **ask first**.
- SQL first: a migration is applied AND verified before the code that depends on it; a migration
  that renames keeps the old column until the code is deployed.
- Wait for the REAL deployment and check the deployed SHA, never assume (<Vercel READY on the
  right commit / Render Live / new Worker version / deploy hook tick>).

## Where the context is
- Each project has its own `CLAUDE.md` (stack, pitfalls, conventions, push policy). Read it.
- Persistent memory (`MEMORY.md` index) maintained according to the framework below.
- Global skills in `~/.claude/skills/`: `ship-to-prod`, `verify-for-real`,
  `resume-after-interruption`, `multi-agent-audit`, `first-principles` <+ your own>. A project
  skill in `<repo>/.claude/skills/` is only visible from that repo.
- Fixed sub-agents in `~/.claude/agents/`: `security-reviewer`, `logic-reviewer`. ⚠️ If Claude
  Code is launched through an app that has its own profile folder, that folder must ALSO see
  `agents/` (symbolic link), otherwise they do not appear in the sub-agent list.
- Journal: `~/.claude/session-log.md` (the timeline). Memory keeps the lessons.

## Project map
| Project | Local path | Repo | What it is | Push policy |
|---|---|---|---|---|
| <name> | `~/<folder>` | <org/repo> | <one line, with the host> | <direct main / staging / branch+PR / never without a green light> |

## Memory framework: write / consolidate / recall / apply
- **Write.** One memory per truly new lesson. Before writing, check it is not already in the code,
  the history or a note. If it would not cost time to rediscover, don't write it. The note's title
  states the LESSON, not the subject.
  **In addition, at the end of any session with real work**: ONE line at the top of
  `~/.claude/session-log.md`: `**YYYY-MM-DD HH:MM** - [project] one-sentence summary. Next step:
  ... (or "nothing pending").`
- **Recall.** The index loads at the start of each session; a note's detail only if it is
  relevant. **Also read the FIRST ~10 lines of `session-log.md`** (recent entries are on top): an
  entry from the last 72 hours that I clearly have not seen = a 1-2 sentence recap BEFORE I ask.
- **Consolidate, checked EVERY session.** "Last consolidation" marker at the top of the index:
  nothing new, nothing to do; otherwise merge duplicates, DELETE (never archive) what is false or
  stale, update the marker. Journal: keep **14 days** (a threshold in days does not depend on the
  pace; "30 entries" kept only 2.5 days in busy weeks), delete the rest.
  ⚠️ **A fixed rule (code convention, guardrail, build/deploy pitfall) belongs in the PROJECT's
  `CLAUDE.md`, not in memory.** CLAUDE.md climbs up the directory tree; memory is scoped per Git
  repository: a rule left in memory is invisible where the code gets written.
- **Apply.** When a recalled memory changes your approach, say so: which one, how.

## Deliverables (optional, if you produce a lot of documents)
- A dated deliverable carries its date in its name (`topic-YYYY-MM-DD.md`) and lives in
  `docs/YYYY-MM/`; an undated `.md` is a living document that stays at the root.
- An audit merges with the previous one on the same topic (status of each finding), it does not
  stack up.
