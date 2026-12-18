# QC Lab skills

Skills that let [Claude](https://claude.ai) work with [QC Lab](https://github.com/tempelaar-team/qclab), the Python package for quantum–classical dynamics.

| Skill | What it does |
|---|---|
| [`qclab-assistant`](qclab-assistant) | A QC Lab assistant: answers questions about QC Lab, walks you through tutorials, runs simulations, and helps you modify or build Models and Algorithms, or develop a new QC Lab-based algorithm. |
| [`qclab-code-check`](qclab-code-check) | Checks QC Lab code against QC Lab's code conventions. |
| [`qclab-docs`](qclab-docs) | QC Lab's documentation conventions and voice. |

Most users only need `qclab-assistant`. It fetches the other two skills from this repository by itself and uses them to check any code it writes for you.

## Try it out

Start a new conversation with Claude and paste:

> Retrieve and use the qclab-assistant skill from https://github.com/tempelaar-team/qclab-skills

Then tell it what you'd like to do, in your own words.

## Install it for regular use

Installing the skill makes it load automatically in every conversation, and it works more reliably than loading it by link.

- **Claude app:** download [`qclab-assistant.skill`](https://github.com/tempelaar-team/qclab-skills/releases/latest/download/qclab-assistant.skill) from the latest release and upload it under your skills in Claude's settings. (The same skill is also available there as [`qclab-assistant.zip`](https://github.com/tempelaar-team/qclab-skills/releases/latest/download/qclab-assistant.zip).)
- **Claude Code:** copy the `qclab-assistant` folder into `~/.claude/skills/`.

## Requirements

The assistant fetches the latest QC Lab code, documentation and checking skills from GitHub at the start of every session, so it needs:

- **Network access to GitHub, and the ability to run code.** In the Claude app, switch on code execution and network access in your settings.
- **`git` and Python.** These are available by default in the Claude app; in Claude Code they must be installed on your computer.

When it needs to run a simulation, the assistant offers to install QC Lab with pip first and waits for your go-ahead.

The assistant can review the code it writes much more rigorously where it can launch subagents, as in Claude Code.

## Licence

The skills in this repository are licensed under the Apache License 2.0 (see `LICENSE`). The exception is the QC Lab paper bundled in the `references/` folders (`accepted_manuscript.pdf`, `supporting_information.pdf`), which is not covered by Apache 2.0; its terms are given in the accompanying `accepted_manuscript_NOTICE.md`.

## About QC Lab

QC Lab is developed by the Tempelaar group at Northwestern University. The code is at [tempelaar-team/qclab](https://github.com/tempelaar-team/qclab). If you use QC Lab in published work, please cite: A. Krotz, A. J. Garzón-Ramírez, E. Byrd, K. Miyazaki and R. Tempelaar, "QC Lab: A Python Package for Quantum–Classical Dynamics", *J. Chem. Theory Comput.* **2026**, *22*, 3144–3152, https://doi.org/10.1021/acs.jctc.5c01818.
