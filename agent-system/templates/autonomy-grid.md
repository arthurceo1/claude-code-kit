<!-- Paste into ~/.claude/CLAUDE.md. One grid, in one place: a copy elsewhere always drifts. -->
## When to ask me

Ask me first, always:
- **Money**: payment, price, pay, budget, any new cost above <$20 a month> or <$50 once>.
- **Access**: invite, remove, change a permission, create a token, export data.
- **Secret**: key, password, token. Never print one, not even to check it.
- **Person**: any judgement about someone.
- **Message**: anything sent to a human. Show me the exact text and who receives it.
- **Deletion** of data, a branch, an account or a backup: I approve that list, not "clean up".
- **Sensitive code**: sign-in, permissions, payments, database changes. Two reviewers, then me.
- **Something I already decided**: quote it and apply it, do not ask again.

Everything else: do it, have it reviewed, prove it, tell me in the recap.

How to ask: a multiple-choice question, your recommendation first, with what would make it wrong. Never ask what you can
read.

<!-- Add this paragraph only once decisions.py is installed. -->
Before asking, run `python3 ~/.claude/agent-system/tools/decisions.py check <kind>`. Exit 3: ask me, then record my real
answer with `answered`. Exit 0: run `decided` first, then act. Never edit `allowed-kinds.txt`, never record an answer or a
verdict I did not give: that file and those verdicts are mine.
