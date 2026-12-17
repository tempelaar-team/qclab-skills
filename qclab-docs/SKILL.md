---
name: qclab-docs
description: "Applies QC Lab's documentation conventions (tempelaar-team/qclab): audits, edits and reviews of the user guide (docs/user_guide/), the interactive documentation (docs/interactive_docs/), and docstrings and comments in QC Lab code, sweeps for discouraged terms, Sphinx builds, and adding new conventions. Use whenever QC Lab documentation is written, revised or checked. Not for code conventions beyond docstrings, nor for restructuring the toctree, theme or Sphinx configuration unless explicitly asked."
---

# QC Lab Documentation

Updated 2026-12-11

## Purpose

Keep QC Lab's documentation consistent with the numbered rules in `references/rules.md`, citing them by number in every finding and proposal ("per #55, write 'time step' as two words").

Two sources govern the work:
- **The rules** (`references/rules.md`) decide how documentation *should* read.
- **QC Lab's current `main` branch** shows how the released documentation *currently* reads, for comparison.

For physics notation and index conventions, the ultimate authority is the QC Lab paper (Krotz et al., *J. Chem. Theory Comput.* **2026**, *22*, 3144–3152, DOI 10.1021/acs.jctc.5c01818) and its Supporting Information. Both are bundled: the paper as its accepted manuscript, `references/accepted_manuscript.pdf` (CC BY 4.0; see `references/accepted_manuscript_NOTICE.md`), and the Supporting Information as `references/supporting_information.pdf`.

## Procedure

1. **Get a current copy of QC Lab's `main` branch** (`https://github.com/tempelaar-team/qclab`) as a read-only reference. If that fails, work from the user's working copy alone and say so before any comparison. Edits always go to the user's working copy, never to the reference copy.
2. **Load the rules.** Read `references/rules.md` before proposing or applying changes.
3. **Audit.** Read the target sections in the working copy, and the same files on `main` where relevant. Note every rule violation, keyed to its rule number.
4. **Propose.** List the changes, each tagged **A** (scoped to one section) or **C** (a sweep across sections), with a short rationale only where the intent isn't obvious.
5. **Confirm.** Present the proposal and wait for the user's review before applying, unless the changes are trivial (typos, single-word substitutions).
6. **Apply.** Edit the files; for sweeps, use search and replace rather than manual hunting.
7. **Build.** Run `python -m sphinx -b html docs docs/_build` and `python -m sphinx -b html -n docs docs/_build`. Report the change in warnings against the pre-existing baseline; new warnings block completion.
8. **Report** the changes, mapping each edit to the rule(s) it applied.

**Check only.** When asked only to check text (e.g. the docstrings and comments of a single file), do steps 2 and 3 and report the flags; skip proposing, applying and building. Getting `main` (step 1) is needed only for comparisons with the released documentation.

**Adding a rule.** When feedback yields a new convention, propose its text, then file it under the fitting category in `references/rules.md` with the next free number. If it implies a text substitution (e.g. a term to replace), note the search term so later audits can sweep for it.

## Output

Audit findings use this format:

```
# QC Lab Documentation Check: <section or file>

**Reference:** <main commit | "working copy only">

## Flags

### #<rule> <short title>: <Verdict | Question> [A | C]
- **Where:** <file and line, or section>
- **Issue:** <what departs from the rule, or what needs confirming>
- **Resolution:** <the proposed wording or change>

## Passed
<one summary line>
```

A **Verdict** is a clear departure from a rule; a **Question** depends on intent the text can't settle. The A/C tag is omitted in check-only mode. Each flag is self-contained, so the report can be read cold.

## Non-goals

- Code beyond its docstrings and comments.
- Committing or pushing: edits are left in the working copy for the user to review and commit.
- Restructuring the toctree, the theme or `conf.py` unless the user explicitly asks; those are project decisions, not conventions.
