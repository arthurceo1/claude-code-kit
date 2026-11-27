---
name: resume-after-interruption
description: "Resume interrupted work without redoing or losing anything, when a session or sub-agents were cut off (account limit, account or machine switch, machine frozen or restarted): job journal and memory, git and disk inventory, each agent's last committed step, check that no other session is already doing the work, relaunch only what is missing with a commit after each step, recap resumed / done / lost. Run it as soon as the user says \"resume\", \"continue\", \"we got cut off\", \"where were you\"."
---

# Resume after an interruption: the real state first, the relaunch second

Why: 94 interruptions in five weeks, 50 of them relaunched. A whole job was redone as a duplicate
of another session's; another time, the history visible after an account switch was 13 hours
behind the disk.

## 1. What was in progress
- `head -n 15 ~/.claude/session-log.md`: recent entries are at the TOP (a `tail` reads the oldest
  ones). For the job: `grep -m 8 -i "<project or topic>" ~/.claude/session-log.md`.
- The job's memory note (link in `MEMORY.md`) and its "next step".
- After an account or machine switch, the visible history may be stale. If the disk is ahead,
  read the largest transcript of the session
  (`find ~/.claude/projects -name '<session-id>.jsonl' -exec ls -lS {} + | head -3`) and extract
  from it, with a small script, the user's messages after the last visible timestamp.

## 2. Inventory, read-only
For each repo of the job:
- `git worktree list`; `git branch -vv | head -30` (unpushed commits: `ahead`);
  `git log --oneline -10 <job branch>`.
- `git status --short | head -30` in each worktree of the job.
- Partial reports and outputs: `ls -lt` of the folder named by the journal or the note.
- Is what was pushed live (deployment status)?
- Never `git stash`, `stash pop`, `reset --hard` or `clean` to get a clear view: these commands
  touch other sessions' work.
- Worktree or files in the temp folder: it empties itself within a few days; whatever was neither
  committed nor copied elsewhere may be lost.

## 3. Nobody else on it
- If your launcher lists open sessions: look at those on the same project or topic.
- Another session is moving this job forward: touch nothing, tell the user.
- A recently modified worktree with no known session: leave it, ask.

## 4. Where each interrupted agent stopped
- Its last step = its last commit, or the last section written in its report. Whatever it
  announced without writing is lost.
- Its uncommitted modified files: re-read them; if they hold up, commit them (tests and typecheck
  redone); otherwise set them aside with a commit on a throwaway branch, never with a stash.

## 5. Relaunch only what is missing
- Agent interrupted in this session (name or id in the history): resume it by message from its
  transcript, context intact. Otherwise a fresh agent (`general-purpose` if it has to write a
  file).
- In every relaunch prompt: what is already done (commits, sections), what remains, "commit after
  each step" (or "write your report section by section"), and "never git stash".
- Serial interruptions by account limit: fewer agents at a time, smaller chunks.
- Whatever has to go to prod goes again through `ship-to-prod`: a review done before the
  interruption only covers the diff it read.

## 6. Recap
- To the user, three lines: resumed (in progress), done (with commit or file), lost (and whether
  it has to be redone).
- The same recap in the job's memory note and in the journal entry.

## What "done" looks like
- Resumed / done / lost list written, each "done" with its commit or its file.
- Nothing committed or written was redone; no duplicate of another session.
- Every relaunched agent received "commit after each step".
