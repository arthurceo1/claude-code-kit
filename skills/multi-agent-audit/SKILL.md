---
name: multi-agent-audit
description: "Run a broad audit or check-up (product, folder, infra, costs, security, data) in 3 to 6 angles handed in parallel to read-only general-purpose sub-agents that each write their report to disk, then cross-check the critical points, synthesis by a fresh-context advisor (strong model), a single dated deliverable in docs/YYYY-MM/ merged with the previous audit on the same topic, a memory note, 5 findings and numbered decisions for the user. Run it as soon as the user says \"audit\", \"check-up\", \"from A to Z\", \"review everything\", \"launch agents in parallel\". NOT for reviewing a diff before a push (see ship-to-prod)."
---

# Multi-agent audit: angles in parallel, one single deliverable

Why: 24 multi-agent audits in a month, 154 reports piled up at the root of a folder, and 5 agents
launched as `Explore` that could not write their report (130 KB re-issued by hand).

## 1. Frame it before launching
- The question in one sentence, the scope (repos, folders, databases, period) and what is out of
  scope.
- The previous audit on the same topic: `grep -i <word> <docs folder>/INDEX.md`, the `audit-*`
  memory notes. Pull out the findings still open (not the whole file): they need rechecking.
- Nobody else on it (if your launcher lists open sessions).
- 3 to 6 angles that do not overlap. Beyond that: two audits.

## 2. Launch the angles, all in the same message
- `subagent_type: "general-purpose"`, never `Explore`: it has no write tool and cannot save its
  report.
- Model written in every call (without it, it is the mid-tier model): `sonnet` by default, `opus`
  for the security angle or a judgment angle.
- Reports in `<docs folder>/YYYY-MM/<topic>-YYYY-MM-DD/<angle>.md`.
- Paste as is into every prompt, after the question, the scope and the angle:
  > Read-only. You write ONLY to <report path>, with the Write tool, section by section as you go:
  > an interruption must not lose everything. Never `git stash`, `stash pop`, `reset --hard`,
  > `clean`, `checkout`, commit or push; to read another branch: `git show <ref>:<file>`. No
  > writes to a database, to prod or to a repo. Bash outputs cut (`head`, `tail`, `-q`). No `tsc`,
  > build or test suite outside the heavy-job queue. Every finding carries its proof: file:line,
  > command and output, query or URL. Separate what was observed from what is assumed. Return a
  > summary of 40 lines at most.
- Large volume (logs, thousands of files, big tables): a sample first.

## 3. Cross-check the critical points
- Critical = money, security or secret, minors, data loss, prod down.
- Each one is replayed before the synthesis (its command, its line, its query), by you or by a 2nd
  agent: confirmed, corrected or withdrawn.
- The parent only reads the summaries and these proofs, never the whole reports.
- Interrupted agent: resume its report where it stops (skill `resume-after-interruption`), not
  the whole angle.

## 4. Synthesis by a fresh-context advisor
- A `general-purpose` sub-agent with `model: "opus"`, which itself reads the reports and the
  previous audit on disk (the paths in the prompt, not the content).
- It writes the single deliverable `<docs folder>/YYYY-MM/<topic>-YYYY-MM-DD.md`: the answer in 3
  lines; findings by severity, each with its proof and the link to its angle report; the status of
  each finding of the previous audit (resolved, still open, new); numbered decisions with options
  and a recommendation.
- The previous audit gets "Replaced by <path of the new one>" as its first line, without being
  deleted: memory notes point to it.

## 5. Memory
- One single note per topic: update the previous audit's (decisions, critical points, deliverable
  path), otherwise create one, with its line in `MEMORY.md`.

## 6. Message to the user
- The answer in 1 to 2 lines, then the 5 findings that matter (one line each), then the
  deliverable's path.
- At the end of the message, under the heading "Decisions for you": numbered decisions, options as
  bullets, your recommendation in one line.
- Fixes come afterwards, on the user's decision, through `ship-to-prod`.

## What "done" looks like
- One report per angle in `docs/YYYY-MM/<topic>-YYYY-MM-DD/`, one single dated deliverable next
  to it, nothing at the root.
- Every finding has its proof; every critical point is confirmed, corrected or withdrawn.
- Previous audit merged (status of its findings) and marked "Replaced by"; memory note up to date.
- Message: 5 findings, then numbered decisions at the end.
