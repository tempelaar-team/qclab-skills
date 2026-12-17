---
name: qclab-code-check
description: "Checks QC Lab code (a Model, Algorithm, Dynamics Driver, Interface, or Tasks, Ingredients and helper functions) against QC Lab's code conventions and returns an annotated list of flags. Use whenever QC Lab code (tempelaar-team/qclab) is to be checked, reviewed or vetted for compliance with QC Lab conventions, whether it lives in the repository or not, even if the conventions are not named explicitly. Not for documentation conventions, performance, numerical validity or bug review."
---

# QC Lab Code Check

Updated 2026-12-11

## Purpose

Check a QC Lab code file against the rules in `references/rules.md` and return flags the author can act on. A check is single-shot: file in, flags out. It holds no memory of earlier runs and can be repeated on evolving code.

Two sources govern a check:
- **The rules** (`references/rules.md`) decide *whether something is a standard*. Every flag traces to a numbered rule; do not invent standards.
- **QC Lab's current `main` branch** decides *what the current building blocks are*: the shared Tasks, Ingredients and functions, the base classes, and the shipped Models and Algorithms as examples of expected shape.

## Procedure

1. **Load the rules.** Read `references/rules.md` in full before assessing anything.
2. **Get a current copy of QC Lab's `main` branch** (`https://github.com/tempelaar-team/qclab`). If that fails, proceed with the rules alone and state at the top of the report that reuse and overlap checks were made without the codebase and may be incomplete.
3. **Identify what the file contains:** a Model, Algorithm, Dynamics Driver or Interface, and/or Tasks, Ingredients and helper functions. That decides which rules apply; skipping an inapplicable rule is correct, not an omission.
4. **Walk the rules against the file.** Several rules can't be judged from names alone: read each unit's **body** against the shared library for duplication (rule 2), supersedes (rule 2), whether a unit earns its existence (rule 9), `has_it`-guarded access (rule 3) and complex-safe forms (rule 15). Basis-agnostic and complex-H rules (5, 6) are checked as patterns; full invariance and correctness need test harnesses and are not established here.
5. **Phrase each finding** as a **Verdict** where a rule is unambiguous and clearly unmet, or as a **Question** where meeting it depends on intent the code can't settle, most importantly whether a bespoke unit truly duplicates a shared one. When unsure, prefer the Question. A genuinely new abbreviation or quantity is not a violation: check that it is formed the QC Lab way and surface it for maintainer review.
6. **Emit the report,** always in the exact structure below.

## Output

```
# QC Lab Code Check: <filename>

**Contents:** <Model | Algorithm | Dynamics Driver | Interface | Tasks/Ingredients/functions | mixed>
**Codebase reference:** <commit | "rules only, codebase unavailable">

## Flags

### #<rule> <short title>: <Verdict | Question>
- **Where:** <function / class / line>
- **Issue:** <what is wrong, or what needs confirming>
- **Resolution:** <what would clear the flag>

## Passed
<one summary line, e.g. "Structure, naming and style rules for an Algorithm were checked and met, apart from the flags above.">

## Not applicable
<rules skipped because the file doesn't engage them>
```

Order flags by rule number; under the same rule, Verdicts before Questions. Each flag is self-contained: someone reading the report cold should understand it and know how to clear it. If nothing is flagged, say so, and still give the Passed and Not applicable sections.

## Non-goals

- Documentation conventions beyond the source-level docstring and comment rules.
- Performance, numerical validity, correctness or bugs. If asked, decline that part and say this check covers conventions only.
- Auto-rejecting a bespoke unit as duplicative; raise it as a Question.
- Rejecting a novel abbreviation for being unfamiliar; surface it for review.
- Carrying state between runs or referring to earlier checks.
