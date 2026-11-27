---
name: first-principles
description: Rebuild a cost or an architecture from its physical floor instead of comparing it to what exists. Run it when the question is "why is it so expensive / so slow", "how much should it cost", before a big infra job, or when facing a vendor price that seems to be simply endured. NOT for a debug, a fix, a code review (see /code-review) or a cleanup (see /simplify).
---

# Theoretical floor

The default reflex compares a cost to yesterday's value. This skill compares it to its physical
minimum. The gap between the two is the only real margin.

## 1. Check the starting number (non-negotiable)

A floor computed on a wrong numerator is worthless, and here the numerator is wrong one time in
two:
- **Measured or estimated?** An estimate still switched on while the measurement exists corrupts
  the whole calculation (real case: vision cost on the P&L).
- **Right unit?** Counting requests when the bill is in bytes produces an audit that is entirely
  off (real case: database egress).
- **Right window?** A monthly peak read on a quiet day says nothing.

If the number is not measured, the first delivery is the measurement, not the analysis.

## 2. Decompose down to the incompressible

List what is actually paid for: GPU-seconds, bytes out, tokens, API calls, human hours. For each
item, a single question: **law of physics or inherited habit?** A vendor price, a plan, a "we have
always done it this way" are never laws.

## 3. Set the floor, compute the ratio

Floor = these incompressible items at spot price, with no extra layer.
Ratio = real cost ÷ floor.
- Ratio under 2: the subject is already tight. Stop there and say so.
- Ratio above 5: it is process, not material. It is worth a project.

## 4. Rebuild, in this order

Delete, then simplify, then speed up, then automate. A deleted step costs nothing and never
breaks. Before proposing a deletion, check that it was not carrying a silent guarantee (auth,
idempotence, withholding, payroll trail).

## Output

Output style of the global CLAUDE.md, without exception: the real number, the floor, the ratio,
one line per lead, the recommendation in one line. No reasoning trace, no "challenged assumptions"
section. An assumption the result depends on = one bullet, with the test that would settle it.
