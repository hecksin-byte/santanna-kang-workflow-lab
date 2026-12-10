# Repo Hygiene — scratch must not become main

## The rule

> **Anything you would not defend in a code review does not get committed as a main file.**

Three destinations, and everything goes to exactly one:

| Destination | For | Committed? |
|---|---|---|
| **The scratchpad** (outside the repo, or `explorations/`) | trying something; you do not yet know if it works | `explorations/` is **tracked** but exempt from the draft-name checks — its own protocol permits versioned/dated files there; clean it up when the exploration ends |
| **The working tree** (`Slides/`, `Quarto/`, `scripts/`, `.claude/`) | the approach you chose and would defend | yes |
| **An archive** (`master_supporting_docs/`, a dated `explorations/` subdir) | superseded work worth keeping for the record | yes, **with a README saying why** |

## Where each kind of file goes

The `CLAUDE.md` folder tree is the layout. Rows it does not cover:

| Kind | Location | Committed? |
|---|---|---|
| Raw inputs | `data/raw/` — read-only; code never writes here | only if the licence allows; never restricted data ([`confidential-data.md`](confidential-data.md)) |
| Generated results | top-level `output/`, never inside `scripts/`; subfolders per project (`tables/`, `figures/`, or by analysis) | tables, figures, logs, `sessionInfo*.txt`: yes — after disclosure clearance on restricted data. Regenerable intermediates (`.rds`, `.parquet`, `.dta`, …): no |
| Hooks | `.claude/hooks/` | yes, when `.claude/settings.json` calls them — a clone would break otherwise; personal hooks go in `settings.local.json` |

## What the checker rejects

`scripts/check-repo-hygiene.py` enforces the details at commit: root clutter, draft names
(`tmp.R`, `scratch_x.py`), superseded copies (`_old`, `_backup`, `_copy`), version-in-filename
(`_v2`, `_final`; `explorations/` exempt), accidental duplicates (`notes 2.md`, `data(1).csv`),
tracked build artifacts, and named archive roots without a README.

- **Edited append-only records.** A commit that edits or removes a committed line of
  `quality_reports/replication-log.md` or `quality_reports/spec-ledger.md` — checked against the
  last commit at pre-commit, and against the base branch in CI. A correction is a new entry;
  a disclosure redaction is committed with `ALLOW_LOG_REWRITE=1` and the reason in the message.

*Numbered pipeline stages are exempt* — `01_explore.R`, `02_clean.R`, `03_analyze.R` are
idiomatic, not drafts.

## Archiving, not deleting

When work is superseded but the record matters — a prior specification, an approach that failed
for an interesting reason, a deck from a previous term:

1. Move it to a **dated** subdirectory: `explorations/2026-08_did-alternative-weighting/`.
2. Add a README with **three lines**: what this was, why it was superseded, and what replaced it.
3. Never edit it again. An archive that changes is not an archive.

## For agents specifically

- Write experiments to the session scratchpad, **not** the repo. If a scratch file must live in
  the repo to be run, put it under `explorations/` and delete it when done.
- **Never** create `foo_v2.R` beside `foo.R` to try something. Edit `foo.R`; git is the undo.
- When an approach is abandoned, **remove its files in the same commit** that lands the chosen
  approach. Do not leave both and let the reader guess which is live.
- If you are unsure whether something is scratch: it is scratch until it passes a gate.
