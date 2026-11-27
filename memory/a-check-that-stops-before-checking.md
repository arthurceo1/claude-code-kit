---
name: a-check-that-stops-before-checking
description: "A check that fails EARLY, on a side step, reads like a check that passes. Real case on Aug 18, 2026: `next build` died on the Google fonts before compiling, and \"error only on the fonts\" was taken for a green light for a whole day."
metadata:
  type: reference
---

<!--
THIS NOTE IS A REAL EXAMPLE, kept as is because the format is what matters.
What makes it a good note:
  1. The `name` is a slug that STATES the lesson, not the project or the date.
  2. The `description` carries the full lesson: it is what is used, later, to decide whether the
     note is relevant. A description like "notes about the build" will never be recalled.
  3. The body tells the concrete case, then GENERALIZES into a rule that can be applied
     elsewhere.
  4. It ends with a warning sign recognizable in a future session.
  5. `type`: user (who the user is) | feedback (how they want us to work) |
     project (job in progress) | reference (durable technical lesson).
  6. Links to other notes are written [[note-name]], without .md.
-->

On the morning of Aug 18, 2026, a production outage (three non-async exports in a `"use server"`
file, which empty the whole module). Countermeasure put in place right away, written into every
agent brief: **run `npx next build` before any push.**

That countermeasure never verified anything. The bundler downloads the Google fonts from its Rust
layer, which ignores the machine's proxy variables: the build failed on `next/font` **before
compiling a single line**. Three successive agents reported "clean build, it only stops on the 2
Google fonts". Nobody was lying: the sentence described exactly what was displayed.

**The rule: a check that gets interrupted before reaching its target does not return a partial
result, it returns an EMPTY result, and an empty result spontaneously reads as "nothing to
report".** The test to apply to any guardrail: *have I already seen it fail for the right reason?*
If it has never been put to the test by feeding it the defect it is supposed to catch, its green
is worthless.

**Concrete warning sign:** a recurring error that we have learned to call "expected" and to skip
mentally (here, the line about the fonts). That is precisely where the check stops, hence the
place from which nothing is verified anymore.
