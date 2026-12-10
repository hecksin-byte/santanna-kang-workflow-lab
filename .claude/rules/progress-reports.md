# GitHub as Memory — issues, progress reports, and the durable record

Three durable stores, each for a different kind of thing:

| Store | Holds | Survives |
|---|---|---|
| **GitHub issues** | authenticated defects and open questions, with evidence | forever, searchable, linkable |
| **Progress reports** (`quality_reports/`) | what was done, why, what remains | on disk; this template's `.gitignore` keeps `session_logs/`, `plans/`, `specs/`, `merges/` out of git — `git add -f` one a coauthor needs |
| **`MEMORY.md`** | generalisable lessons worth carrying to the *next* project | forever, committed |

## 1. Issues are the defect memory

An issue is not a to-do list entry. It is **the durable record of a defect, its evidence, its
repair, and the limits of that repair**, written so that none of it can disappear into a
branch, a chat, or a commit message. Which work gets an issue, the evidence standard, and the
closing comment: [`issue-ledger.md`](issue-ledger.md).

**Open one when** a bounded check authenticates a violation of a documented contract, a
statistical law, an invariant, a reproducibility requirement, or a user-facing promise.

**Do not quietly fix an authenticated defect.** A silent repair destroys the record, and the
next person cannot distinguish a deliberate change from a regression.

## 2. Work records

Record what was tried and abandoned, and why it failed, in the WORKSTATE file or the relevant
report (CLAUDE.md, "Work records are split").

## 3. `MEMORY.md` is the lesson memory

Lessons reach `MEMORY.md` only through [`/promote-memory`](../skills/promote-memory/SKILL.md) (CLAUDE.md, "[LEARN] tags").

## 4. Correcting the record

When a previously reported claim turns out to be wrong, **the correction leads** — first
sentence of the next report, not a footnote in a later one. A record that quietly stops
mentioning a retracted finding is worse than one that never mentioned it, because it reads as
consistent.

When results are re-run at higher fidelity, the new artifact **supersedes** the old
*explicitly*, and predecessors are preserved unchanged as the record.

## 5. Commits are the status record

When the user asks for commits, commit each stage as it lands — **including failures, plainly
labelled** — and push only when the user asks.
