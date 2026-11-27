---
name: a-regex-that-lists-phrasings-loses-every-pass
description: "A guard that ENUMERATES cases (word list, regex of phrasings) never converges under review: every pass finds one more phrasing. Real case on Oct 14, 2026: 6 review passes on a \"minor\" filter; the generic rule (\"any number from 10 to 17 in a reason = a hint\") held in one pass."
metadata:
  type: reference
---

<!--
SECOND EXAMPLE NOTE, real as well. What it shows beyond the first one:
  1. The lesson comes from a LOOP (6 passes), not from a single incident: the pattern is what
     matters.
  2. The body gives the warning sign that lets you recognize the situation next time.
  3. The [[...]] link ties together two lessons of the same family (a guard that does not guard).
-->

A filter had to recognize "an age under 18" in a reason written by a model.
Version 1: `minor|under 18|underage`. Every review found a phrasing that was missing
("age: 16", "less than 18", "just turned 17", "born 2010", "16F", "11th grade"...).
Six review passes, thirteen defects, all of the same family.

What ended the series: giving up enumeration for a rule on the FORM ("any isolated number from 10
to 17 in a moderation reason is a hint") and reading the SOURCE (the reason written by the model)
rather than its conclusion (the verdict), which depended on the old regex.

**The rule: when a 2nd review pass finds "one more case" of the same type, the defect is not the
list, it is having a list. Change the rule, do not lengthen it.**

**Concrete warning sign:** a fix that adds an alternative to a regex or a word to a list. Once, it
passes; twice, it is the shape of the guard that is wrong. See
[[a-check-that-stops-before-checking]].
