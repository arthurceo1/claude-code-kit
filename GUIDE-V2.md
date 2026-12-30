# Guide V2: from a Claude that answers to a Claude that works

V1 explained how to write rules, memory, skills and hooks. V2 adds what comes next: a team of agents, what wakes them,
what they decide alone, and how the system learns from its mistakes. Everything described here ships in this kit.
(Version française : [GUIDE-V2.fr.md](GUIDE-V2.fr.md).)

**The idea in one sentence**: an agent is not a session that stays open. It is a one-page brief, a trigger, a limit and a
proof. The session itself is disposable.

## 1. The structure

```mermaid
flowchart TD
  H[You] -->|goal, decisions| D[One session per domain]
  E[Schedule] -->|wakes| D
  X[Event: issue, alert] -->|reader without rights, opinion| H
  D -->|precise task| S[Disposable sub-agents]
  S -->|summary| D
  D -->|before a hard choice| A[Read-only advisors]
  D -->|before shipping| R[Two fresh reviewers]
  D <-->|needs, zones| B[Shared board]
  D -->|errors, choices| J[Journals]
  J -->|rule, test, autonomy| D
```

| Role | What it does | What it never does |
|---|---|---|
| **Domain session** (acquisition, support, finance...) | reads its brief, works, writes in its zone | write in someone else's zone |
| **Sub-agent** | one task: search, code, review. Returns a summary | talk to you, last more than an hour or two |
| **Reviewers** (`logic-reviewer`, `security-reviewer`) | review without knowing the story of the code | fix it themselves |
| **Advisors** (`advisor`, `contradictor`) | settle a choice, or break a plan | act |
| **Script without AI** | watches, counts, wakes, applies a fixed rule | judge |

Who gives work to whom: you or an event to a domain session, the session to its sub-agents. No permanent "boss agent": it
fills up, and it becomes the point where everything stops. Sessions hand work to each other through a shared board
(`board.py`), not through you.

**One domain = one page**: copy `agent-system/templates/domain-agent.md`. The line that matters most is "Decides alone".
If you cannot fill it in, you do not have an agent yet, you have an assistant.

## 2. Where it runs and what wakes an agent

On a computer that never sleeps (an old one will do), in the app or the terminal. Three triggers:

1. **A schedule**: a scheduled task with its prompt written in a file. For a report, a check, a clean-up.
2. **An event**: a small script without AI looks at a source every few minutes and starts Claude only when there is
   something new. A quiet pass costs nothing. Full example: `wake.py` watches GitHub issues, has each new one read by a
   Claude without rights, files its opinion in `~/.claude/agent-system/inbox/` and sends you a notification. To run it
   every 5 minutes: `templates/wake.plist` on a Mac, `cron` on Linux.
3. **Another agent**: a line in `board.py`, read by the other session when it starts working.

A session woken at fixed hours is not a failure: it is the right shape. What turns it into an employee is the rest: a
decision it may take, a proof it must give, a limit.

## 3. Autonomy

Write **one** list of what goes through you, in your global `CLAUDE.md`: money, access, secrets, people, messages,
deletions, sensitive code, decisions already taken (`templates/autonomy-grid.md`). Everything else gets done, reviewed,
proven, and told to you afterwards.

Autonomy is then **earned**, one kind of question at a time (`decisions.py`):

- you alone write the list of kinds that may open, in
  `~/.claude/agent-system/allowed-kinds.txt`, one per line (`layout`, `file-naming`...): any other is refused;
- the agent asks a multiple-choice question, its recommendation first, and records your answer;
- after 20 answers in a row that match its recommendation, that kind of question is no longer asked; a
  single disagreement puts the counter back to zero;
- the choices it makes alone are judged later; more than 2 wrong in the last 20 and it asks again, from zero;
- with 20 choices waiting for a verdict it stops too: no review, no autonomy;
- money, access, secrets, people, deletions, messages, legal: never, even after 1,000 good answers.

Its limit: the agent is the one who records your answers. Nothing technical prevents a false record, so read
`decisions.py report` every week and give the verdicts yourself.

**The trap**: an agent that reads text written by a stranger (issue, web page, customer message) can receive orders hidden
in it. That agent may only read. It writes its opinion; a person or a fixed script acts.

## 4. Keeping memory without filling up

A control tower fills up because its memory is its conversation, and all of it is read again at every message. The rule:
**state lives in files, the session is disposable.**

| What lasts | Where |
|---|---|
| Permanent rules | `CLAUDE.md` |
| Mission, sources and limits of the domain | its one-page brief |
| Dated lessons | one note per lesson, with a short index |
| Work in progress and waiting | `board.py` |
| What was done | the journal, one line per session |
| Long results | a file; the session keeps only the summary |

In practice: one session = one subject. Around 60% of the context, it finishes, writes its journal line, and the next one
starts from the brief. A simple test: imagine the session vanishes. Whatever you would lose should have been
written in a file.

Every recorded fact carries its source, its date and what would make it false. A figure older than 7 days is read again at
the source.

## 5. Improvement: a loop, not magic

Claude does not retrain itself on your machine. What improves is what it reads and what stops it. The loop:

1. **Record** a defect found in review, a red test, a correction from you: `errors.py add`, with the cause and a "family"
   (the kind of mistake).
2. **Encode** the rule as hard as you can: a test or a hook that fails by itself, else a skill, else `CLAUDE.md`.
3. **Prove** it: `errors.py prove` runs the control and records the rule only if it passes. Before that, break the code on
   purpose and watch the control fail: a control never seen red proves nothing.
4. **Replay** every week: `errors.py replay` reruns all controls, `errors.py report` shows the rules without proof, the
   overdue ones, and the families that come back.

**How to know it really improves**: not by the number of rules, which only goes up. Watch these three figures:

- error families that come back (must fall): a repeat says the rule did not hold, so change the design, do not add a
  sentence;
- questions asked to you per week (must fall) **together with** the wrong choices found later (must stay low);
- rules proven by a command, out of the total (must rise).

And remove: a rule the model would follow anyway costs you at every message. Review at 30 days; it serves or it goes.

## 6. Where to start

**Week 1, a single agent.** Take your most useful automatic check and give it **one** harmless, reversible action to do
alone, a proof to give, a daily limit. Write its brief. Paste the autonomy grid, without its last paragraph.
**Week 2, the loop.** Install `errors.py` and `decisions.py`, create `allowed-kinds.txt` with two or three harmless
kinds, and add the last paragraph of the grid. Take your last ten error notes: how many have a control that
fails by itself? Start with those that came back.
**Week 3, the event.** Replace a scheduled task that often says "nothing new" with a `wake.py`. Add `watchdog.py`,
once a day: a broken robot is silent, exactly like a healthy one. Its registry is a `jobs.json` file (example at the top
of the script). To schedule it, ask Claude to adapt `wake.plist`.
**Week 4, the second domain.** Only then `board.py`, which is useless with a single session.

Stop: permanent control towers, the agent with no decision to take, the same rule written in two places, the second agent
before the first has held for two weeks.

## 7. Install

In Claude Code, opened in the kit folder:

```
Read GUIDE-V2.md and agent-system/. Compare them with my current configuration, then propose, point by point, what is worth
adopting, without overwriting anything. Once I agree: copy agent-system/tools to ~/.claude/agent-system/tools, the two new
agents to ~/.claude/agents, add autonomy-grid.md and CLAUDE-agent-system.md to my global CLAUDE.md, in my language, and
autonomous-job-rules.md to the CLAUDE.md of the folder of my scheduled jobs. Run the tool tests. Then ask me, as
multiple-choice questions, what you need to write the brief of my first domain.
```

| File | Role |
|---|---|
| `agents/advisor.md`, `agents/contradictor.md` | advisor and devil's advocate, read-only |
| `agent-system/templates/` | autonomy grid, domain brief, rules for jobs without a human, work between sessions |
| `agent-system/tools/decisions.py` | autonomy earned per kind of question |
| `agent-system/tools/errors.py` | mistakes, rules, proofs |
| `agent-system/tools/board.py` | needs between sessions, one writer per zone |
| `agent-system/tools/wake.py`, `watchdog.py` | wake on event, alert on silence |

The tools need Python 3.9 and macOS or Linux (on Windows: WSL). `wake.py` also needs `gh` and `claude`, signed in; a
scheduled task does not always see the same programs as your terminal, so read its log after the first pass. It reports new
issues only, not new replies. For `--project`, give a folder without keys or `.env` files: the agent can read everything
in it. The thresholds (20, 2, 30 days) are starting points, at the top of each script.
